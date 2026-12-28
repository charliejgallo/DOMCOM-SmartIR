"""What each transmitter is asked to send, whatever format the code is in.

Every test goes through a real entity: a service of Home Assistant comes in
and what the transmitter was asked to do is compared with the device file.

Skipped when Home Assistant is not installed.
"""

from urllib.parse import unquote
import asyncio
import contextlib
import json

import pytest

pytest.importorskip("homeassistant")

import requests  # noqa: E402
from homeassistant.exceptions import HomeAssistantError  # noqa: E402

from conftest import ROOT  # noqa: E402
from custom_components.smartir import controller  # noqa: E402
from custom_components.smartir.code_converter import decode_to_pulses  # noqa: E402
from test_code_converter import close  # noqa: E402
from test_platforms import BLASTER, BROADLINK, call, commands, device  # noqa: E402

XIAOMI = {"controller_type": "Xiaomi", "remote_entity": "remote.test"}
LOOKIN = {"controller_type": "LOOKin", "remote_host": "192.0.2.7"}
ESPHOME = {"controller_type": "ESPHome", "esphome_service": "bedroom_send_raw"}
MQTT = {"controller_type": "MQTT", "mqtt_topic": "ir/bedroom/send"}
ZHA = {
    "controller_type": "ZHA",
    "zha_ieee": "a4:c1:38:00:11:22:33:44",
    "zha_endpoint_id": 1,
    "zha_cluster_id": 57348,
    "zha_cluster_type": "in",
    "zha_command": 2,
    "zha_command_type": "server",
}
SERVICES = (
    ("remote", "send_command"),
    ("mqtt", "publish"),
    ("esphome", ESPHOME["esphome_service"]),
    ("zha", "issue_zigbee_cluster_command"),
)
# The longest time a Tuya blaster can hold, in microseconds.
TUYA_LIMIT = 0xFFFF


@contextlib.asynccontextmanager
async def transmitter(config_dir, platform, code, controller_data):
    """Run one entity on a transmitter; yields (hass, entity id, calls).

    Each call is kept as (domain, service, data). The entity stays in YAML,
    where every transmitter can be written.
    """
    async with device(config_dir, platform, code, controller_data, unique_id=None) as (
        hass,
        entity,
        _,
    ):
        sent = []

        async def record(service_call):
            sent.append(
                (service_call.domain, service_call.service, dict(service_call.data))
            )

        for domain, service in SERVICES:
            hass.services.async_register(domain, service, record)
        yield hass, entity, sent


async def cool(hass, entity, sent):
    """Start cooling and return the only call that came out of it."""
    assert (await call(hass, entity, "set_hvac_mode", hvac_mode="cool")).state == "cool"
    (only,) = sent
    sent.clear()
    return only


def stored(number, *path):
    """Return one code of an air conditioner of the library and its format."""
    file = ROOT / "codes" / "climate" / f"{number}.json"
    data = json.loads(file.read_text(encoding="utf-8"))
    node = data["commands"]
    for key in path:
        node = node[key]
    assert isinstance(node, str)
    return node, data["commandsEncoding"]


def same_signal(code, encoding, sent, sent_encoding, limit=None):
    """Whether what went out is the stored signal, within the rounding."""
    expected = decode_to_pulses(code, encoding)
    if limit:
        expected = [min(pulse, limit) for pulse in expected]
    return close(expected, decode_to_pulses(sent, sent_encoding))


def lookin(monkeypatch, status=200):
    """Answer for the LOOKin with a status; returns the requests it gets."""
    asked = []

    def get(url, timeout=None):
        asked.append((url, timeout))
        response = requests.Response()
        response.status_code = status
        return response

    monkeypatch.setattr(controller.requests, "get", get)
    return asked


def test_xiaomi_gets_pronto_for_a_code_of_another_format(tmp_path):
    code, encoding = stored(1832, "cool", "low", "18")

    async def run():
        async with transmitter(tmp_path, "climate", 1832, XIAOMI) as (
            hass,
            entity,
            sent,
        ):
            domain, service, data = await cool(hass, entity, sent)
            assert (domain, service) == ("remote", "send_command")
            assert set(data) == {"entity_id", "command"}
            assert data["entity_id"] == "remote.test"
            prefix, _, pronto = data["command"].partition(":")
            assert prefix == "pronto"
            assert pronto.startswith("0000 ")
            assert same_signal(code, encoding, pronto, "Pronto")

    asyncio.run(run())


def test_xiaomi_own_format_goes_out_untouched(tmp_path):
    """Its "Raw" is not a list of times and cannot be converted."""
    code, encoding = stored(3260, "cool", "low", "16")
    assert encoding == "Raw"

    async def run():
        async with transmitter(tmp_path, "climate", 3260, XIAOMI) as (
            hass,
            entity,
            sent,
        ):
            domain, service, data = await cool(hass, entity, sent)
            assert (domain, service) == ("remote", "send_command")
            assert data == {"entity_id": "remote.test", "command": "raw:" + code}

    asyncio.run(run())


def test_lookin_gets_pronto_in_the_address(tmp_path, monkeypatch):
    code, encoding = stored(1832, "cool", "low", "18")
    asked = lookin(monkeypatch)

    async def run():
        async with transmitter(tmp_path, "climate", 1832, LOOKIN) as (
            hass,
            entity,
            sent,
        ):
            state = await call(hass, entity, "set_hvac_mode", hvac_mode="cool")
            assert state.state == "cool"
            assert not sent
            ((url, timeout),) = asked
            start = "http://192.0.2.7/commands/ir/prontohex/"
            assert url.startswith(start)
            assert same_signal(
                code, encoding, unquote(url.removeprefix(start)), "Pronto"
            )
            # Without a limit a LOOKin that is off would hold the command for ever.
            assert timeout and timeout <= 30

    asyncio.run(run())


def test_lookin_times_go_out_untouched(tmp_path, monkeypatch):
    code, encoding = stored(5520, "cool", "auto", "16")
    assert encoding == "Raw"
    asked = lookin(monkeypatch)

    async def run():
        async with transmitter(tmp_path, "climate", 5520, LOOKIN) as (
            hass,
            entity,
            _,
        ):
            state = await call(hass, entity, "set_hvac_mode", hvac_mode="cool")
            assert state.state == "cool"
            ((url, _),) = asked
            assert unquote(url) == "http://192.0.2.7/commands/ir/raw/" + code
            # Nothing but the code can end up in the address.
            assert " " not in url

    asyncio.run(run())


@pytest.mark.parametrize("status", [404, 500])
def test_lookin_answer_with_an_error_is_reported(tmp_path, monkeypatch, status):
    """The LOOKin answered, but it did not send: the device keeps its state."""
    asked = lookin(monkeypatch, status)

    async def run():
        async with transmitter(tmp_path, "climate", 1832, LOOKIN) as (
            hass,
            entity,
            _,
        ):
            with pytest.raises(HomeAssistantError) as raised:
                await call(hass, entity, "set_hvac_mode", hvac_mode="cool")
            assert raised.value.translation_key == "send_failed"
            assert str(status) in raised.value.translation_placeholders["error"]
            await hass.async_block_till_done()
            assert len(asked) == 1
            assert hass.states.get(entity).state == "off"

    asyncio.run(run())


def test_esphome_gets_signed_times(tmp_path):
    """Marks are positive and spaces negative, in microseconds."""
    code, encoding = stored(1832, "cool", "low", "18")

    async def run():
        async with transmitter(tmp_path, "climate", 1832, ESPHOME) as (
            hass,
            entity,
            sent,
        ):
            domain, service, data = await cool(hass, entity, sent)
            assert (domain, service) == ("esphome", "bedroom_send_raw")
            assert set(data) == {"command"}
            times = data["command"]
            assert all(type(time) is int for time in times)
            assert all(time > 0 for time in times[0::2])
            assert all(time < 0 for time in times[1::2])
            assert close(decode_to_pulses(code, encoding), [abs(t) for t in times])

    asyncio.run(run())


@pytest.mark.parametrize(
    ("number", "path"),
    [(7032, ("cool", "auto", "16")), (5520, ("cool", "auto", "16"))],
)
def test_esphome_gets_a_list_from_times_written_as_text(tmp_path, number, path):
    """Whether the file has a JSON list or numbers separated by spaces."""
    code, encoding = stored(number, *path)
    assert encoding == "Raw"
    times = [int(time) for time in code.strip("[] ").replace(",", " ").split()]
    assert len(times) > 100

    async def run():
        async with transmitter(tmp_path, "climate", number, ESPHOME) as (
            hass,
            entity,
            sent,
        ):
            domain, service, data = await cool(hass, entity, sent)
            assert (domain, service) == ("esphome", "bedroom_send_raw")
            assert data == {"command": times}

    asyncio.run(run())


def test_zha_gets_a_tuya_code(tmp_path):
    code, encoding = stored(1832, "cool", "low", "18")
    assert max(decode_to_pulses(code, encoding)) > TUYA_LIMIT

    async def run():
        async with transmitter(tmp_path, "climate", 1832, ZHA) as (hass, entity, sent):
            domain, service, data = await cool(hass, entity, sent)
            assert (domain, service) == ("zha", "issue_zigbee_cluster_command")
            tuya = data.pop("params")
            assert data == {
                "ieee": "a4:c1:38:00:11:22:33:44",
                "endpoint_id": 1,
                "cluster_id": 57348,
                "cluster_type": "in",
                "command": 2,
                "command_type": "server",
            }
            assert set(tuya) == {"code"}
            assert same_signal(code, encoding, tuya["code"], "Tuya", TUYA_LIMIT)

    asyncio.run(run())


def test_zha_file_goes_out_untouched(tmp_path):
    """The files written for ZHA hold Tuya codes under the label "Raw"."""
    code, encoding = stored(1266, "cool", "none", "auto", "17")
    assert encoding == "Raw"

    async def run():
        async with transmitter(tmp_path, "climate", 1266, ZHA) as (hass, entity, sent):
            domain, service, data = await cool(hass, entity, sent)
            assert (domain, service) == ("zha", "issue_zigbee_cluster_command")
            assert data["params"] == {"code": code}

    asyncio.run(run())


def test_mqtt_publishes_a_raw_file_untouched(tmp_path):
    """Only what listens on that topic knows the format, here a Tasmota."""
    codes = commands("fan", 1175)
    assert json.loads(codes["default"]["1"])["Protocol"] == "NEC"

    async def run():
        async with transmitter(tmp_path, "fan", 1175, MQTT) as (hass, entity, sent):
            assert (await call(hass, entity, "turn_on")).state == "on"
            assert sent == [
                (
                    "mqtt",
                    "publish",
                    {"topic": "ir/bedroom/send", "payload": codes["default"]["1"]},
                )
            ]
            sent.clear()
            assert (await call(hass, entity, "turn_off")).state == "off"
            assert [data["payload"] for _, _, data in sent] == [codes["off"]]

    asyncio.run(run())


def test_mqtt_publishes_a_tuya_code_labelled_raw_untouched(tmp_path):
    """On a generic topic the label counts, not what the code looks like."""
    code, encoding = stored(1071, "cool", "auto", "18")
    assert encoding == "Raw"

    async def run():
        async with transmitter(tmp_path, "climate", 1071, MQTT) as (hass, entity, sent):
            domain, service, data = await cool(hass, entity, sent)
            assert (domain, service) == ("mqtt", "publish")
            assert data == {"topic": "ir/bedroom/send", "payload": code}

    asyncio.run(run())


def test_mqtt_publishes_other_formats_as_a_list_of_times(tmp_path):
    code, encoding = stored(1832, "cool", "low", "18")

    async def run():
        async with transmitter(tmp_path, "climate", 1832, MQTT) as (hass, entity, sent):
            domain, service, data = await cool(hass, entity, sent)
            assert (domain, service) == ("mqtt", "publish")
            assert set(data) == {"topic", "payload"}
            assert data["topic"] == "ir/bedroom/send"
            times = json.loads(data["payload"])
            assert all(time > 0 for time in times[0::2])
            assert all(time < 0 for time in times[1::2])
            assert close(decode_to_pulses(code, encoding), [abs(t) for t in times])

    asyncio.run(run())


def test_ufor11_publishes_a_tuya_code_for_zigbee2mqtt(tmp_path):
    code, encoding = stored(1832, "cool", "low", "18")
    assert max(decode_to_pulses(code, encoding)) > TUYA_LIMIT

    async def run():
        async with transmitter(tmp_path, "climate", 1832, BLASTER) as (
            hass,
            entity,
            sent,
        ):
            domain, service, data = await cool(hass, entity, sent)
            assert (domain, service) == ("mqtt", "publish")
            assert set(data) == {"topic", "payload"}
            assert data["topic"] == "zigbee2mqtt/blaster/set"
            payload = json.loads(data["payload"])
            assert set(payload) == {"ir_code_to_send"}
            assert same_signal(
                code, encoding, payload["ir_code_to_send"], "Tuya", TUYA_LIMIT
            )

    asyncio.run(run())


def test_ufor11_file_goes_out_untouched(tmp_path):
    """The files written for it hold Tuya codes under the label "Raw"."""
    code, encoding = stored(1071, "cool", "auto", "18")
    assert encoding == "Raw"

    async def run():
        async with transmitter(tmp_path, "climate", 1071, BLASTER) as (
            hass,
            entity,
            sent,
        ):
            _, _, data = await cool(hass, entity, sent)
            assert json.loads(data["payload"]) == {"ir_code_to_send": code}

    asyncio.run(run())


def test_broadlink_gets_its_own_codes_untouched(tmp_path):
    """And nothing about repeats or pauses unless they are set up."""
    code, encoding = stored(1832, "cool", "low", "18")
    assert encoding == "Base64"

    async def run():
        async with transmitter(tmp_path, "climate", 1832, BROADLINK) as (
            hass,
            entity,
            sent,
        ):
            domain, service, data = await cool(hass, entity, sent)
            assert (domain, service) == ("remote", "send_command")
            assert data == {"entity_id": "remote.test", "command": ["b64:" + code]}

    asyncio.run(run())


def test_broadlink_gets_a_packet_for_a_code_of_another_format(tmp_path):
    code, encoding = stored(6666, "cool", "low", "16")
    assert encoding == "Pronto"

    async def run():
        async with transmitter(tmp_path, "climate", 6666, BROADLINK) as (
            hass,
            entity,
            sent,
        ):
            _, _, data = await cool(hass, entity, sent)
            (packet,) = data["command"]
            assert packet.startswith("b64:")
            assert same_signal(code, encoding, packet.removeprefix("b64:"), "Base64")

    asyncio.run(run())


def test_broadlink_is_told_the_repeats_and_the_pause_set_up(tmp_path):
    code, _ = stored(1832, "cool", "low", "18")
    remote = {**BROADLINK, "num_repeats": 3, "delay_secs": 0.4}

    async def run():
        async with transmitter(tmp_path, "climate", 1832, remote) as (
            hass,
            entity,
            sent,
        ):
            _, _, data = await cool(hass, entity, sent)
            assert data == {
                "entity_id": "remote.test",
                "command": ["b64:" + code],
                "num_repeats": 3,
                "delay_secs": 0.4,
            }

    asyncio.run(run())


def test_broadlink_gets_the_codes_of_a_command_in_one_call(tmp_path):
    """The other transmitters take one code at a time, in the same order."""
    first, second = commands("media_player", 1020)["sources"]["Channel 10"]
    assert first != second

    async def run(remote):
        config_dir = tmp_path / remote["controller_type"]
        async with transmitter(config_dir, "media_player", 1020, remote) as (
            hass,
            entity,
            sent,
        ):
            await call(hass, entity, "turn_on")
            sent.clear()
            await call(hass, entity, "select_source", source="Channel 10")
            return [data for _, _, data in sent]

    (data,) = asyncio.run(run(BROADLINK))
    assert data["command"] == ["b64:" + first, "b64:" + second]

    one, another = asyncio.run(run(BLASTER))
    for code, data in ((first, one), (second, another)):
        tuya = json.loads(data["payload"])["ir_code_to_send"]
        assert same_signal(code, "Base64", tuya, "Tuya", TUYA_LIMIT)
