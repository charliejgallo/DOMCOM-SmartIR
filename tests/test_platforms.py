"""Tests of the four platforms on a real Home Assistant core.

Skipped when Home Assistant is not installed.
"""

import asyncio
import base64
import contextlib
import json
import logging

import pytest

pytest.importorskip("homeassistant")

from homeassistant import auth, bootstrap, core, loader  # noqa: E402
from homeassistant.components.climate.const import HVAC_MODES  # noqa: E402
from homeassistant.config_entries import ConfigEntries  # noqa: E402
from homeassistant.exceptions import HomeAssistantError  # noqa: E402
from homeassistant.setup import async_setup_component  # noqa: E402

from conftest import ROOT  # noqa: E402
from custom_components.smartir.code_converter import decode_to_pulses  # noqa: E402
from custom_components.smartir.device_data import DeviceData  # noqa: E402
from custom_components.smartir.recognize import signature  # noqa: E402

BLASTER = {"controller_type": "UFOR11", "mqtt_topic": "zigbee2mqtt/blaster/set"}
BROADLINK = {"controller_type": "Broadlink", "remote_entity": "remote.test"}


@contextlib.asynccontextmanager
async def home(config_dir):
    """Run Home Assistant with SmartIR available; yields (hass, service calls)."""
    component = config_dir / "custom_components" / "smartir"
    component.mkdir(parents=True)
    source = ROOT / "custom_components" / "smartir"
    for path in [*source.glob("*.py"), source / "manifest.json"]:
        (component / path.name).symlink_to(path)
    (component / "translations").symlink_to(source / "translations")
    (component / "codes").symlink_to(ROOT / "codes")

    hass = core.HomeAssistant(str(config_dir))
    loader.async_setup(hass)
    hass.config_entries = ConfigEntries(hass, {})
    await bootstrap.async_load_base_functionality(hass)
    hass.auth = await auth.auth_manager_from_config(hass, [], [])
    hass.set_state(core.CoreState.running)
    calls = []

    async def record(call):
        calls.append(dict(call.data))

    hass.services.async_register("mqtt", "publish", record)
    hass.services.async_register("remote", "send_command", record)
    try:
        yield hass, calls
    finally:
        await hass.async_stop(force=True)


@contextlib.asynccontextmanager
async def device(config_dir, platform, code, controller=BLASTER, **config):
    """Run one entity set up in YAML; yields (hass, entity id, service calls)."""
    async with home(config_dir) as (hass, calls):
        hass.states.async_set("sensor.room", "27.5")
        hass.states.async_set("binary_sensor.power", "off")
        entity = {
            "platform": "smartir",
            "name": "Test",
            "unique_id": "test",
            "device_code": code,
            "delay": 0.001,
            "controller_data": controller,
            **config,
        }
        entity = {key: value for key, value in entity.items() if value is not None}
        assert await async_setup_component(hass, platform, {platform: [entity]})
        await hass.async_block_till_done()
        yield hass, f"{platform}.test", calls


async def call(hass, entity_id, service, **data):
    """Call a service of the entity's domain and return its new state."""
    await hass.services.async_call(
        entity_id.split(".")[0],
        service,
        {"entity_id": entity_id, **data},
        blocking=True,
    )
    await hass.async_block_till_done()
    return hass.states.get(entity_id)


def commands(platform, code):
    """Return the commands of a device file of the library."""
    path = ROOT / "codes" / platform / f"{code}.json"
    return json.loads(path.read_text(encoding="utf-8"))["commands"]


@pytest.mark.parametrize("unique_id", ["test", None])
def test_climate(tmp_path, caplog, unique_id):
    """With an identifier it moves to the interface; without it, it does not."""

    async def run():
        async with device(
            tmp_path,
            "climate",
            1832,
            BROADLINK,
            temperature_sensor="sensor.room",
            unique_id=unique_id,
        ) as (hass, entity, calls):
            assert len(hass.config_entries.async_entries("smartir")) == bool(unique_id)
            codes = commands("climate", 1832)
            state = hass.states.get(entity)
            assert state.state == "off"
            assert state.attributes["current_temperature"] == 27.5
            assert state.attributes["temperature_unit"] == "°C"
            assert state.attributes["temperature"] == 18

            # A new device, never used before, turns off and on.
            await call(hass, entity, "turn_off")
            assert calls.pop()["command"] == ["b64:" + codes["off"]]
            assert (await call(hass, entity, "turn_on")).state == "heat"

            state = await call(
                hass, entity, "set_temperature", temperature=22, hvac_mode="cool"
            )
            assert state.state == "cool"
            assert state.attributes["temperature"] == 22
            assert state.attributes["hvac_action"] == "cooling"
            assert calls.pop()["command"] == ["b64:" + codes["cool"]["low"]["22"]]

            assert (await call(hass, entity, "toggle")).state == "off"
            assert (await call(hass, entity, "toggle")).state == "cool"

    asyncio.run(run())
    problems = [
        r.getMessage()
        for r in caplog.records
        if r.levelno >= logging.WARNING and r.name.startswith("custom_components")
    ]
    assert not problems


def test_climate_power_sensor(tmp_path):
    async def run():
        async with device(
            tmp_path, "climate", 1832, power_sensor="binary_sensor.power"
        ) as (hass, entity, calls):
            hass.states.async_set("binary_sensor.power", "on")
            await hass.async_block_till_done()
            assert hass.states.get(entity).state == "heat"
            assert hass.states.get(entity).attributes["on_by_remote"]
            assert not calls

    asyncio.run(run())


def test_fan(tmp_path):
    async def run():
        async with device(
            tmp_path, "fan", 1040, power_sensor="binary_sensor.power"
        ) as (hass, entity, calls):
            assert (await call(hass, entity, "turn_on")).state == "on"
            assert "ir_code_to_send" in json.loads(calls[-1]["payload"])
            assert (await call(hass, entity, "turn_off")).state == "off"
            hass.states.async_set("binary_sensor.power", "on")
            await hass.async_block_till_done()
            assert hass.states.get(entity).state == "on"

    asyncio.run(run())


@pytest.mark.parametrize("code", [1000, 1020])
def test_light(tmp_path, code):
    async def run():
        async with device(tmp_path, "light", code) as (hass, entity, calls):
            assert (await call(hass, entity, "turn_on")).state == "on"
            calls.clear()
            # "off" is a list of two codes in these files: one message each.
            assert (await call(hass, entity, "turn_off")).state == "off"
            assert len(calls) == 2
            for sent in calls:
                code_sent = json.loads(sent["payload"])["ir_code_to_send"]
                assert base64.b64decode(code_sent)

    asyncio.run(run())


def test_media_player(tmp_path):
    async def run():
        async with device(tmp_path, "media_player", 1000, BROADLINK) as (
            hass,
            entity,
            calls,
        ):
            codes = commands("media_player", 1000)
            assert (await call(hass, entity, "turn_on")).state == "on"
            for _ in range(2):  # assumed on, then assumed off
                calls.clear()
                await call(hass, entity, "volume_up")
                (code,) = (c["command"][0].removeprefix("b64:") for c in calls)
                assert signature(decode_to_pulses(code, "Base64")) == signature(
                    decode_to_pulses(codes["volumeUp"], "Base64")
                )
                assert (await call(hass, entity, "turn_off")).state == "off"
            calls.clear()
            await call(hass, entity, "select_source", source="Channel 11")
            assert len(set(calls[-1]["command"])) == 2  # one press and another

    asyncio.run(run())


@pytest.mark.parametrize(
    ("platform", "code", "service", "data"),
    [
        ("climate", 1832, "set_hvac_mode", {"hvac_mode": "cool"}),
        ("fan", 1040, "turn_on", {}),
        ("light", 1000, "turn_on", {}),
        ("media_player", 1000, "turn_on", {}),
    ],
)
def test_a_failed_send_is_reported(tmp_path, platform, code, service, data):
    """The error reaches whoever asked, and the device keeps its state."""

    async def run():
        async with device(tmp_path, platform, code) as (hass, entity, calls):
            assert hass.states.get(entity).state == "off"

            async def fail(_):
                raise HomeAssistantError("the blaster is gone")

            hass.services.async_register("mqtt", "publish", fail)
            with pytest.raises(HomeAssistantError) as raised:
                await call(hass, entity, service, **data)
            assert raised.value.translation_key == "send_failed"
            assert (
                "the blaster is gone"
                in (raised.value.translation_placeholders["error"])
            )
            await hass.async_block_till_done()
            assert hass.states.get(entity).state == "off"
            assert not calls

    asyncio.run(run())


@pytest.mark.parametrize(
    "change",
    [
        {"maxTemperature": 1e308},
        {"maxTemperature": float("inf")},
        {"minTemperature": float("nan")},
        {"minTemperature": -1e9},
        {"maxTemperature": 10},
    ],
)
def test_temperatures_out_of_reason_are_refused(change):
    """A huge maximum used to keep the validator busy for ever."""
    path = ROOT / "codes" / "climate" / "1832.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    check = {"hvac_modes": [mode for mode in HVAC_MODES if mode != "off"]}

    def valid(device):
        return asyncio.run(DeviceData.check_file("x.json", device, "climate", check))

    assert valid(dict(data)) is True
    assert valid(data | change) is False


def test_two_commands_at_once_are_both_kept(tmp_path):
    """Each one changes its own setting, whatever the order they run in."""

    async def run():
        async with device(tmp_path, "climate", 1832, BROADLINK) as (
            hass,
            entity,
            calls,
        ):
            await call(
                hass, entity, "set_temperature", temperature=24, hvac_mode="cool"
            )
            await call(hass, entity, "set_fan_mode", fan_mode="low")
            calls.clear()
            await asyncio.gather(
                call(hass, entity, "set_temperature", temperature=20),
                call(hass, entity, "set_fan_mode", fan_mode="mid"),
            )
            state = hass.states.get(entity)
            assert state.attributes["temperature"] == 20
            assert state.attributes["fan_mode"] == "mid"
            code = commands("climate", 1832)["cool"]["mid"]["20"]
            assert calls[-1]["command"] == ["b64:" + code]

    asyncio.run(run())


def test_fan_changes_speed_while_it_swings(tmp_path):
    """The key that starts the swing is not pressed again for a new speed."""

    async def run():
        topic = {"controller_type": "MQTT", "mqtt_topic": "fan"}
        async with device(tmp_path, "fan", 3201, topic) as (hass, entity, calls):
            codes = commands("fan", 3201)
            await call(hass, entity, "turn_on", percentage=25)
            assert calls[-1]["payload"] == codes["default"]["1"]
            state = await call(hass, entity, "oscillate", oscillating=True)
            assert calls[-1]["payload"] == codes["oscillate"]
            assert state.attributes["oscillating"] is True
            state = await call(hass, entity, "set_percentage", percentage=100)
            assert calls[-1]["payload"] == codes["default"]["4"]
            assert state.attributes["oscillating"] is True
            assert state.attributes["percentage"] == 100

    asyncio.run(run())


@pytest.mark.parametrize("platform", ["fan", "light", "media_player"])
def test_files_whose_commands_are_not_codes_are_refused(platform):
    """A custom file with a mistake is an invalid file, not an error later on."""
    path = sorted((ROOT / "codes" / platform).glob("*.json"))[0]
    data = json.loads(path.read_text(encoding="utf-8"))

    def valid(device):
        return asyncio.run(DeviceData.check_file("x.json", device, platform, {}))

    assert valid(dict(data)) is True
    assert valid({k: v for k, v in data.items() if k != "commands"}) is False
    assert valid(data | {"commands": {}}) is False
    assert valid(data | {"commands": "JgBQAAAB"}) is False
    assert valid(data | {"commands": data["commands"] | {"off": 5}}) is False
    assert valid(data | {"commands": data["commands"] | {"off": ["a", 5]}}) is False
    deep = "JgBQAAAB"
    for _ in range(12):
        deep = {"more": deep}
    assert valid(data | {"commands": data["commands"] | {"sources": deep}}) is False
