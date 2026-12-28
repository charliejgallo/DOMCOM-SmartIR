"""Tests of the devices added and edited from the interface."""

import asyncio
import json
from types import MappingProxyType

import pytest

pytest.importorskip("homeassistant")

from homeassistant.components.infrared import (  # noqa: E402
    InfraredEmitterEntity,
    InfraredReceivedSignal,
    InfraredReceiverEntity,
)
from homeassistant.config_entries import ConfigEntry, ConfigEntryState  # noqa: E402
from homeassistant.core import State  # noqa: E402
from homeassistant.const import EntityCategory  # noqa: E402
from homeassistant.exceptions import HomeAssistantError  # noqa: E402
from homeassistant.helpers import (  # noqa: E402
    area_registry as ar,
    device_registry as dr,
    entity_registry as er,
    issue_registry as ir,
    label_registry as lr,
    restore_state,
)
from homeassistant.helpers.data_entry_flow import FlowManagerIndexView  # noqa: E402
from homeassistant.setup import async_setup_component  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

import code_converter as cc  # noqa: E402
from conftest import ROOT  # noqa: E402
from custom_components.smartir import (  # noqa: E402
    config_flow,
    controller,
    library,
    recognize,
    trial,
)
from custom_components.smartir.yaml_import import async_import_yaml  # noqa: E402
from test_platforms import call, commands, home  # noqa: E402

EMITTER = "infrared.blaster"
ADVANCED = {
    "delay": 0,
    "power_sensor_delay": 10,
    "power_sensor_restore_state": True,
}


class Emitter(InfraredEmitterEntity):
    """An emitter that keeps what it is asked to send."""

    _attr_name = "Blaster"
    _attr_unique_id = "blaster"

    def __init__(self):
        self.sent = []

    async def async_send_command(self, command):
        # As Zigbee2MQTT does: one timing over 16 bits and nothing is sent.
        assert all(0 < abs(t) <= 0xFFFF for t in command.get_raw_timings())
        self.sent.append(command)


class Receiver(InfraredReceiverEntity):
    """A receiver whose signals are given by the test."""

    _attr_name = "Ear"
    _attr_unique_id = "ear"

    def receive(self, pulses):
        timings = [p if i % 2 == 0 else -p for i, p in enumerate(pulses)]
        self._handle_received_signal(InfraredReceivedSignal(timings=timings))


async def add_emitter(hass):
    """Add an emitter in the area Quincho."""
    assert await async_setup_component(hass, "infrared", {})
    emitter = Emitter()
    await hass.data["infrared"].async_add_entities([emitter])
    area = ar.async_get(hass).async_create("Quincho")
    er.async_get(hass).async_update_entity(EMITTER, area_id=area.id)
    await hass.async_block_till_done()
    return emitter, area.id


def add_sensors(hass, name, area_id, *kinds, **options):
    """Add a device with one sensor per kind; returns their entity ids."""
    source = ConfigEntry(
        version=1,
        minor_version=1,
        domain="other",
        title="Other",
        data={},
        options={},
        source="user",
        unique_id=name,
        discovery_keys=MappingProxyType({}),
        subentries_data=(),
    )
    hass.config_entries._entries[source.entry_id] = source
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=source.entry_id, identifiers={("other", name)}
    )
    dr.async_get(hass).async_update_device(device.id, area_id=area_id)
    return [
        er.async_get(hass)
        .async_get_or_create(
            "sensor",
            "other",
            f"{name}_{kind}",
            suggested_object_id=f"{name}_{kind}",
            original_device_class=kind,
            device_id=device.id,
            config_entry=source,
            **options,
        )
        .entity_id
        for kind in kinds
    ]


async def follow(flows, result, *steps):
    """Answer the steps of a flow, checking that the interface can draw them."""
    for step in steps:
        result = await flows.async_configure(result["flow_id"], step)
        if result["type"] == "form":
            json.dumps(FlowManagerIndexView(flows)._prepare_result_json(result))
    return result


def menu(step):
    """Return the answer that picks an option of a menu."""
    return {"next_step_id": step}


def suggested(result):
    """Return the values a form proposes."""
    return {
        str(key): key.description["suggested_value"]
        for key in result["data_schema"].schema
        if key.description and "suggested_value" in key.description
    }


async def start(hass, *steps):
    """Start adding a device."""
    flows = hass.config_entries.flow
    result = await flows.async_init("smartir", context={"source": "user"})
    assert result["type"] == "menu"
    return await follow(flows, result, *steps)


async def edit(hass, entry, *steps):
    """Edit a device."""
    flows = hass.config_entries.options
    result = await follow(flows, await flows.async_init(entry.entry_id), *steps)
    await hass.async_block_till_done()
    return result


async def add_climate(hass, **settings):
    """Add the Sanyo of the library; returns its entry and the last form."""
    form = await start(
        hass,
        menu("climate"),
        {"infrared_entity": EMITTER},
        menu("manufacturer"),
        {"manufacturer": "Sanyo"},
        {"device_code": "1502"},
        menu("accept"),
    )
    assert form["step_id"] == "details", form
    result = await follow(
        hass.config_entries.flow,
        form,
        {"name": "Aire Quincho", "advanced": ADVANCED, **settings},
    )
    assert result["type"] == "create_entry", result
    await hass.async_block_till_done()
    return result["result"], form


def test_add_use_and_remove(tmp_path):
    async def run():
        async with home(tmp_path) as (hass, _):
            emitter, area_id = await add_emitter(hass)
            sensors = add_sensors(hass, "room", area_id, "temperature", "humidity")
            hass.states.async_set(sensors[0], "27.5", {"unit_of_measurement": "°C"})
            entry, form = await add_climate(
                hass, temperature_sensor=sensors[0], humidity_sensor=sensors[1]
            )
            assert suggested(form) == {
                "name": "Air conditioner Quincho",
                "temperature_sensor": sensors[0],
                "humidity_sensor": sensors[1],
            }
            entity = "climate.aire_quincho"
            state = hass.states.get(entity)
            assert state.attributes["friendly_name"] == "Aire Quincho"
            assert state.attributes["current_temperature"] == 27.5
            (device,) = dr.async_entries_for_config_entry(
                dr.async_get(hass), entry.entry_id
            )
            assert (device.name, device.area_id) == ("Aire Quincho", area_id)

            await call(
                hass, entity, "set_temperature", temperature=24, hvac_mode="cool"
            )
            path = ROOT / "codes" / "climate" / "1502.json"
            encoding = json.loads(path.read_text())["commandsEncoding"]
            fan = state.attributes["fan_mode"]
            code = commands("climate", 1502)["cool"][fan]["24"]
            timings = emitter.sent[-1].get_raw_timings()
            assert [abs(t) for t in timings] == cc.decode_to_pulses(code, encoding)
            assert all((t > 0) == (i % 2 == 0) for i, t in enumerate(timings))
            assert emitter.sent[-1].modulation == 38000

            # Renaming the sensor or the emitter does not break the device.
            registry = er.async_get(hass)
            registry.async_update_entity(sensors[0], new_entity_id="sensor.patio")
            registry.async_update_entity(EMITTER, new_entity_id="infrared.patio")
            hass.states.async_set("sensor.patio", "30", {"unit_of_measurement": "°C"})
            await asyncio.sleep(0.1)
            await hass.async_block_till_done()
            assert entry.state is ConfigEntryState.LOADED
            assert hass.states.get(entity).attributes["current_temperature"] == 30
            emitter.sent.clear()
            await call(hass, entity, "turn_off")
            assert emitter.sent

            assert await hass.config_entries.async_remove(entry.entry_id)
            await hass.async_block_till_done()
            assert hass.states.get(entity) is None

    asyncio.run(run())


def test_edit(tmp_path):
    async def run():
        async with home(tmp_path) as (hass, calls):
            _, area_id = await add_emitter(hass)
            sensors = add_sensors(hass, "room", area_id, "temperature", "humidity")
            entry, _ = await add_climate(hass, temperature_sensor=sensors[0])

            form = await edit(hass, entry, menu("settings"))
            assert suggested(form)["temperature_sensor"] == sensors[0]
            await follow(
                hass.config_entries.options,
                form,
                {
                    "humidity_sensor": sensors[1],
                    "advanced": {**ADVANCED, "power_sensor_delay": 20},
                },
            )
            assert "temperature_sensor" not in entry.options
            assert entry.options["power_sensor_delay"] == 20

            result = await edit(
                hass,
                entry,
                menu("code_source"),
                menu("code"),
                {"device_code": "1832"},
                menu("accept"),
            )
            assert result["type"] == "create_entry"
            assert (
                hass.states.get("climate.aire_quincho").attributes["device_code"]
                == 1832
            )
            assert "humidity_sensor" in entry.options

            topic = "zigbee2mqtt/blaster/set"
            await edit(
                hass,
                entry,
                menu("emitter"),
                {"manual": True},
                {"controller_type": "UFOR11"},
                {"mqtt_topic": topic},
                menu("accept"),
            )
            await call(hass, "climate.aire_quincho", "turn_on")
            assert calls[-1]["topic"] == topic

    asyncio.run(run())


def test_errors(tmp_path):
    async def run():
        async with home(tmp_path) as (hass, _):
            await add_emitter(hass)
            flows = hass.config_entries.flow
            form = await start(hass, menu("fan"), {})
            assert form["errors"] == {"infrared_entity": "emitter_required"}
            brand = await start(
                hass,
                menu("fan"),
                {"infrared_entity": EMITTER},
                menu("manufacturer"),
                {"manufacturer": "Nobody"},
            )
            assert brand["errors"] == {"manufacturer": "manufacturer_required"}
            assert (await follow(flows, brand, {"manufacturer": "argo"}))[
                "step_id"
            ] == "model"
            form = await follow(flows, form, {"infrared_entity": EMITTER}, menu("code"))
            # Radio codes can only be sent by a Broadlink.
            radio = next(
                path.stem
                for path in sorted((ROOT / "codes" / "fan").glob("*.json"))
                if is_radio(path)
            )
            for code, error in (
                ("abc", "code_not_a_number"),
                ("../1", "code_not_a_number"),
                ("99999", "code_not_found"),
                (radio, "code_incompatible"),
            ):
                form = await follow(flows, form, {"device_code": code})
                assert form["errors"] == {"device_code": error}, code

    asyncio.run(run())


def is_radio(path):
    """Whether the codes of a device file cannot become infrared timings."""
    data = json.loads(path.read_text(encoding="utf-8"))
    code = data["commands"]
    while not isinstance(code, str):
        code = next(iter(code.values() if isinstance(code, dict) else code))
    try:
        cc.decode_to_pulses(code, data["commandsEncoding"])
    except ValueError:
        return True
    return False


@pytest.mark.parametrize(
    ("platform", "code"), [("fan", 1040), ("light", 1000), ("media_player", 1000)]
)
def test_other_devices_without_emitters(tmp_path, platform, code):
    async def run():
        async with home(tmp_path) as (hass, calls):
            settings = {"device_class": "tv"} if platform == "media_player" else {}
            result = await start(
                hass,
                menu(platform),
                {"controller_type": "UFOR11"},
                {"mqtt_topic": "zigbee2mqtt/blaster/set"},
                menu("code"),
                {"device_code": str(code)},
                menu("accept"),
                {"name": "Test", "advanced": ADVANCED, **settings},
            )
            assert result["type"] == "create_entry", result
            await hass.async_block_till_done()
            assert (await call(hass, f"{platform}.test", "turn_on")).state == "on"
            assert calls

    asyncio.run(run())


def test_suggested_sensors(tmp_path):
    async def run():
        async with home(tmp_path) as (hass, _):
            _, area_id = await add_emitter(hass)
            other = ar.async_get(hass).async_create("Taller")

            async def proposed():
                form = await start(
                    hass,
                    menu("climate"),
                    {"infrared_entity": EMITTER},
                    menu("code"),
                    {"device_code": "1502"},
                    menu("accept"),
                )
                values = suggested(form)
                return values.get("temperature_sensor"), values.get("humidity_sensor")

            add_sensors(hass, "far", other.id, "temperature", "humidity")
            add_sensors(
                hass,
                "chip",
                area_id,
                "temperature",
                entity_category=EntityCategory.DIAGNOSTIC,
            )
            assert await proposed() == (None, None)

            # A panel that only measures temperature loses to the full sensor.
            add_sensors(hass, "panel", area_id, "temperature")
            assert await proposed() == ("sensor.panel_temperature", None)
            add_sensors(hass, "room", area_id, "temperature", "humidity")
            assert await proposed() == (
                "sensor.room_temperature",
                "sensor.room_humidity",
            )

            # With two candidates it does not guess, unless the area has its own.
            add_sensors(hass, "second", area_id, "temperature", "humidity")
            assert await proposed() == (None, None)
            hass.states.async_set(
                "sensor.second_temperature",
                "20",
                {"device_class": "temperature", "unit_of_measurement": "°C"},
            )
            ar.async_get(hass).async_update(
                area_id, temperature_entity_id="sensor.second_temperature"
            )
            assert await proposed() == ("sensor.second_temperature", None)

    asyncio.run(run())


def add_blaster(hass, name, number):
    """Register a blaster the way Zigbee2MQTT does; returns its emitter."""
    source = ConfigEntry(
        version=1,
        minor_version=1,
        domain="mqtt",
        title="MQTT",
        data={},
        options={},
        source="user",
        unique_id=f"mqtt{number}",
        discovery_keys=MappingProxyType({}),
        subentries_data=(),
    )
    hass.config_entries._entries[source.entry_id] = source
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=source.entry_id,
        identifiers={("mqtt", f"zigbee2mqtt_{number}")},
        name=name,
    )
    return er.async_get(hass).async_get_or_create(
        "infrared",
        "mqtt",
        f"{number}_ir_emitter",
        suggested_object_id=f"{name}_ir_emitter",
        original_device_class="emitter",
        device_id=device.id,
        config_entry=source,
    )


def in_yaml(name, topic, **config):
    """Return an air conditioner the way it is written in YAML."""
    return {
        "platform": "smartir",
        "name": name,
        "device_code": 1832,
        "controller_data": {
            "controller_type": "UFOR11",
            "mqtt_topic": f"zigbee2mqtt/{topic}/set",
        },
        **config,
    }


def test_yaml_devices_move_to_the_interface(tmp_path):
    async def run():
        async with home(tmp_path) as (hass, calls):
            registry = er.async_get(hass)
            area = ar.async_get(hass).async_create("Quincho")
            label = lr.async_get(hass).async_create("AC").label_id
            emitter = add_blaster(hass, "iRQuincho", 1)
            add_blaster(hass, "Twin", 2)
            add_blaster(hass, "Twin", 3)
            # What a version without the interface left behind: a renamed entity
            # with an area, and the last state.
            old = registry.async_get_or_create(
                "climate",
                "smartir",
                "quincho_ac",
                suggested_object_id="my_own_id",
                original_name="Aire Quincho",
            )
            registry.async_update_entity(
                old.entity_id, name="Sanyo", area_id=area.id, labels={label}
            )
            # Another one named as its device, which must not keep the area.
            two = registry.async_get_or_create(
                "climate",
                "smartir",
                "two",
                suggested_object_id="two",
                original_name="Two",
            )
            registry.async_update_entity(two.entity_id, area_id=area.id)
            last = {"temperature": 25, "fan_mode": "mid", "hvac_mode": "cool"}
            restore_state.async_get(hass).last_states_by_entity_registry_id[old.id] = (
                restore_state.StoredState(
                    State(old.entity_id, "cool", last), None, dt_util.utcnow()
                )
            )

            config = [
                in_yaml(
                    "Aire Quincho",
                    "iRQuincho",
                    unique_id="quincho_ac",
                    delay=0.2,
                    temperature_sensor="sensor.gone",
                ),
                in_yaml("Two", "Twin", unique_id="two"),
                in_yaml("Loose", "Nothing"),
            ]
            assert await async_setup_component(hass, "climate", {"climate": config})
            await hass.async_block_till_done()

            entries = {e.title: e for e in hass.config_entries.async_entries("smartir")}
            assert set(entries) == {"Sanyo", "Two"}
            options = entries["Sanyo"].options
            assert options["controller_data"] == {
                "controller_type": "Infrared",
                "infrared_entity": emitter.id,
            }
            assert options["delay"] == 0.2
            assert options["temperature_sensor"] == "sensor.gone"
            # Two blasters share the name: it keeps the topic.
            assert (
                entries["Two"].options["controller_data"]
                == config[1]["controller_data"]
            )

            new = registry.async_get("climate.my_own_id")
            assert new.id == old.id
            assert new.config_entry_id == entries["Sanyo"].entry_id
            assert new.labels == {label}
            two = registry.async_get(two.entity_id)
            assert two.area_id is None
            assert dr.async_get(hass).async_get(two.device_id).area_id == area.id
            assert dr.async_get(hass).async_get(new.device_id).area_id == area.id
            state = hass.states.get("climate.my_own_id")
            assert state.attributes["friendly_name"] == "Sanyo"
            assert (state.state, state.attributes["temperature"]) == ("cool", 25)
            assert state.attributes["fan_mode"] == "mid"
            assert sorted(hass.states.async_entity_ids("climate")) == [
                "climate.loose",
                "climate.my_own_id",
                "climate.two",
            ]

            issues = ir.async_get(hass).issues
            listed = issues[("smartir", "yaml_imported")].translation_placeholders
            assert listed == {"devices": "- Aire Quincho\n- Two"}
            listed = issues[("smartir", "yaml_without_id")].translation_placeholders
            assert listed == {"devices": "- Loose"}
            assert not calls

            # The next start finds them already moved.
            assert await async_import_yaml(hass, "climate", config[0])
            assert len(hass.config_entries.async_entries("smartir")) == 2

    asyncio.run(run())


def test_translations_match():
    """Both languages have the same texts."""

    def keys(node):
        return {k: keys(v) if isinstance(v, dict) else None for k, v in node.items()}

    folder = ROOT / "custom_components" / "smartir" / "translations"
    english, spanish = (
        json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))
        for name in ("en", "es")
    )
    assert keys(english) == keys(spanish)


def test_trial(tmp_path):
    async def run():
        async with home(tmp_path) as (hass, _):
            emitter, _ = await add_emitter(hass)
            flows = hass.config_entries.flow
            result = await start(
                hass,
                menu("climate"),
                {"infrared_entity": EMITTER},
                menu("code"),
                {"device_code": "1502"},
            )
            assert result["step_id"] == "test"
            shown = result["description_placeholders"]
            assert shown["settings"].startswith("cool · ")
            assert shown["settings"].endswith(" · 24 °C")
            assert not emitter.sent

            def sent():
                (command,) = emitter.sent
                emitter.sent.clear()
                return [abs(t) for t in command.get_raw_timings()]

            path = ROOT / "codes" / "climate" / "1502.json"
            data = json.loads(path.read_text(encoding="utf-8"))
            encoding = data["commandsEncoding"]
            fan = shown["settings"].split(" · ")[1]
            result = await follow(flows, result, menu("test_on"))
            assert result["step_id"] == "test_sent"
            code = data["commands"]["cool"][fan]["24"]
            assert sent() == cc.decode_to_pulses(code, encoding)
            result = await follow(flows, result, menu("test_off"))
            assert sent() == cc.decode_to_pulses(data["commands"]["off"], encoding)

            # It goes round the codes of the manufacturer, back to the first.
            total = int(shown["total"])
            assert total > 1
            seen = [shown["code"]]
            for _ in range(total):
                result = await follow(flows, result, menu("test_next"))
                assert result["step_id"] == "test"
                seen.append(result["description_placeholders"]["code"])
            assert seen[0] == seen[-1]
            assert len(set(seen)) == total
            assert not emitter.sent

            async def fail(command):
                raise HomeAssistantError("out of reach")

            emitter.async_send_command = fail
            result = await follow(flows, result, menu("test_on"))
            assert result["step_id"] == "test_failed"
            assert result["description_placeholders"]["error"] == "out of reach"

    asyncio.run(run())


def test_recognize_the_remote(tmp_path, monkeypatch):
    async def run():
        async with home(tmp_path) as (hass, _):
            emitter, _ = await add_emitter(hass)
            receiver = Receiver()
            await hass.data["infrared"].async_add_entities([receiver])
            flows = hass.config_entries.flow

            async def hear(result, *signals):
                assert result["type"] == "progress"
                await asyncio.sleep(0.05)
                for pulses in signals:
                    receiver.receive(pulses)
                task = flows._progress[result["flow_id"]]._capture
                await task
                await hass.async_block_till_done()
                return await flows.async_configure(result["flow_id"])

            data = json.loads((ROOT / "codes/climate/1502.json").read_text())
            encoding = data["commandsEncoding"]
            cool = data["commands"]["cool"]["low"]

            def remote(code):
                # A capture is never exact.
                pulses = cc.decode_to_pulses(code, encoding)
                return [int(pulse * 1.04) + 20 for pulse in pulses]

            result = await start(
                hass,
                menu("climate"),
                {"infrared_entity": EMITTER},
                menu("recognize"),
            )
            assert result["step_id"] == "recognize"
            result = await follow(flows, result, {"receiver": receiver.entity_id})
            result = await hear(result, [500, 500, 500], remote(cool["24"]))
            assert result["step_id"] == "recognize_found", result
            assert result["description_placeholders"]["signals"] == "1"
            result = await follow(flows, result, menu("recognize_again"))
            result = await hear(result, remote(cool["19"]))
            assert result["description_placeholders"]["signals"] == "2"

            # A signal of no file does not lose the codes already found.
            result = await follow(flows, result, menu("recognize_again"))
            result = await hear(result, [4000, 2000] + [500, 500, 500, 1500] * 40)
            assert result["step_id"] == "recognize_unknown"
            monkeypatch.setattr(config_flow, "CAPTURE_SECONDS", 0.1)
            result = await follow(flows, result, menu("recognize_again"))
            result = await hear(result)
            assert result["step_id"] == "recognize_silent"
            result = await follow(flows, result, menu("recognize_again"))
            result = await hear(result, [500, 500, 500])
            assert result["step_id"] == "recognize_unreadable"
            assert not emitter.sent

            result = await follow(flows, result, menu("recognize_choose"))
            (key,) = result["data_schema"].schema
            options = result["data_schema"].schema[key].config["options"]
            labels = {o["value"]: o["label"] for o in options}
            assert labels["1502"].startswith("cool · low · 19 → Sanyo 1502")
            result = await follow(flows, result, {"device_code": "1502"})
            assert result["step_id"] == "test"
            assert result["description_placeholders"]["total"] == str(len(options))

            # Closing the window stops listening.
            result = await follow(flows, result, menu("code_source"), menu("recognize"))
            result = await follow(flows, result, {"receiver": receiver.entity_id})
            task = flows._progress[result["flow_id"]]._capture
            flows.async_abort(result["flow_id"])
            await asyncio.sleep(0.05)
            assert task.cancelled()

    asyncio.run(run())


def test_modes_and_temperatures(tmp_path):
    async def run():
        async with home(tmp_path) as (hass, _):
            await add_emitter(hass)
            entry, _ = await add_climate(hass)
            entity = "climate.aire_quincho"
            before = hass.states.get(entity).attributes
            assert before["hvac_modes"] == ["cool", "dry", "fan_only", "off"]
            plain = dict(entry.options)
            await call(hass, entity, "set_temperature", temperature=30, hvac_mode="dry")

            async def change(**values):
                return await edit(
                    hass,
                    entry,
                    menu("settings"),
                    {"advanced": {**ADVANCED, **values}},
                )

            result = await change(modes=[])
            assert result["errors"] == {"base": "modes_required"}
            result = await change(min_temp=25, max_temp=20)
            assert result["errors"] == {"base": "invalid_temperatures"}
            assert entry.options == plain

            await change(modes=["cool", "fan_only"], min_temp=20, max_temp=28)
            assert entry.options["hidden_modes"] == ["dry"]
            after = hass.states.get(entity).attributes
            assert after["hvac_modes"] == ["cool", "fan_only", "off"]
            assert (after["min_temp"], after["max_temp"]) == (20, 28)
            # What it was set to is no longer offered.
            assert after["temperature"] == 28
            assert after["hvac_mode"] == "cool"

            # The form shows them, and going back leaves nothing behind.
            form = await edit(hass, entry, menu("settings"))
            fields = form["data_schema"].schema["advanced"].schema.schema
            shown = {str(key): key.default() for key in fields if key.default}
            assert shown["modes"] == ["cool", "fan_only"]
            assert (shown["min_temp"], shown["max_temp"]) == (20, 28)
            limits = {"min_temp": before["min_temp"], "max_temp": before["max_temp"]}
            await change(modes=["cool", "dry", "fan_only"], **limits)
            assert entry.options == plain

    asyncio.run(run())


def test_signature():
    def signal(bits, header=(9000, 4500)):
        pulses = list(header)
        for bit in bits:
            pulses += [560, 1690 if bit == "1" else 560]
        return [*pulses, 560]

    one, two = "10110010" * 4, "01001101" * 4
    gap = [40000]
    assert recognize.signature(signal(one)) == (one,)
    assert recognize.signature(signal(one) + gap + signal(one)) == (one,)
    frames = signal(one) + gap + signal(two)
    assert recognize.signature(frames) == (one, two)
    assert recognize.signature(frames + gap + frames) == (one, two)
    # The short signal of a key held down does not count.
    assert recognize.signature(signal(one) + gap + [9000, 2250, 560]) == (one,)
    assert recognize.signature([560] * 41) is None
    assert recognize.signature([]) is None


def test_every_file_of_the_library_can_be_tried():
    for platform in ("climate", "fan", "light", "media_player"):
        for path in (ROOT / "codes" / platform).glob("*.json"):
            data = json.loads(path.read_text(encoding="utf-8"))
            commands_on, settings = trial.on_commands(platform, data)
            assert settings, path
            assert commands_on, path
            assert trial.off_commands(data), path
            for command in [*commands_on, *trial.off_commands(data)]:
                assert isinstance(command, (str, list)), path


def test_every_file_of_the_library_is_listed():
    for platform in ("climate", "fan", "light", "media_player"):
        listed = {file.code for file in library.list_devices(platform)}
        files = {p.stem for p in (ROOT / "codes" / platform).glob("*.json")}
        assert files <= listed


def test_codes_the_transmitter_cannot_send_are_refused(tmp_path):
    """Formats of another transmitter, which no timings can be made from."""
    files = {
        name: json.loads((ROOT / "codes" / f"{name}.json").read_text(encoding="utf-8"))
        for name in ("climate/3260", "fan/1175", "climate/1832")
    }
    for name, controller, can in (
        ("climate/3260", "Infrared", False),
        ("climate/3260", "ESPHome", False),
        ("climate/3260", "Broadlink", False),
        ("climate/3260", "Xiaomi", True),
        ("fan/1175", "Infrared", False),
        ("fan/1175", "ESPHome", False),
        ("fan/1175", "MQTT", True),
        ("climate/1832", "Infrared", True),
        ("climate/1832", "ESPHome", True),
        ("climate/1832", "UFOR11", True),
    ):
        assert config_flow._can_send(files[name], controller) is can, (name, controller)

    async def run():
        async with home(tmp_path) as (hass, _):
            await add_emitter(hass)
            form = await start(
                hass,
                menu("climate"),
                {"infrared_entity": EMITTER},
                menu("code"),
                {"device_code": "3260"},
            )
            assert form["errors"] == {"device_code": "code_incompatible"}

    asyncio.run(run())


def test_trial_alternates_the_toggle(tmp_path):
    """Each press of the trial is a new press of the key of the remote."""

    async def run():
        async with home(tmp_path) as (hass, _):
            emitter, _ = await add_emitter(hass)
            flows = hass.config_entries.flow
            # A Philips TV, whose remote is RC6.
            result = await start(
                hass,
                menu("media_player"),
                {"infrared_entity": EMITTER},
                menu("code"),
                {"device_code": "1003"},
            )
            assert result["step_id"] == "test"
            for _ in range(3):
                result = await follow(flows, result, menu("test_on"))
                assert result["step_id"] == "test_sent"
            first, second, third = (
                [abs(timing) for timing in command.get_raw_timings()]
                for command in emitter.sent
            )
            assert first != second
            assert first == third

    asyncio.run(run())


def test_edit_a_device_whose_file_is_gone(tmp_path, monkeypatch):
    """Only another code can be chosen, and the device works again."""
    base = tmp_path / "library"
    own = base / "custom_codes" / "climate"
    own.mkdir(parents=True)
    (base / "codes").symlink_to(ROOT / "codes")
    source = ROOT / "codes" / "climate" / "1502.json"
    (own / "9999.json").write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
    monkeypatch.setattr(library, "BASE", base)

    async def run():
        async with home(tmp_path) as (hass, _):
            await add_emitter(hass)
            form = await start(
                hass,
                menu("climate"),
                {"infrared_entity": EMITTER},
                menu("code"),
                {"device_code": "9999"},
                menu("accept"),
            )
            result = await follow(
                hass.config_entries.flow, form, {"name": "Own", "advanced": ADVANCED}
            )
            entry = result["result"]
            await hass.async_block_till_done()
            assert entry.state is ConfigEntryState.LOADED

            (own / "9999.json").unlink()
            await hass.config_entries.async_reload(entry.entry_id)
            await hass.async_block_till_done()
            assert entry.state is ConfigEntryState.SETUP_ERROR

            result = await hass.config_entries.options.async_init(entry.entry_id)
            assert result["step_id"] == "missing_code"
            assert result["menu_options"] == ["code_source"]
            assert result["description_placeholders"] == {"code": "9999"}
            result = await follow(
                hass.config_entries.options,
                result,
                menu("code_source"),
                menu("code"),
                {"device_code": "1502"},
                menu("accept"),
            )
            assert result["type"] == "create_entry"
            await hass.async_block_till_done()
            assert entry.options["device_code"] == 1502
            assert entry.state is ConfigEntryState.LOADED

    asyncio.run(run())


def test_yaml_devices_with_a_repeated_identifier(tmp_path):
    """Only the first one moves, and a notice names the other."""

    async def run():
        async with home(tmp_path) as (hass, _):
            devices = [
                in_yaml("One", "a", unique_id="same"),
                in_yaml("Two", "b", unique_id="same"),
            ]
            assert await async_setup_component(hass, "climate", {"climate": devices})
            await hass.async_block_till_done()
            entries = hass.config_entries.async_entries("smartir")
            assert [entry.title for entry in entries] == ["One"]
            issues = ir.async_get(hass).issues
            repeated = issues[("smartir", "yaml_repeated_id")]
            assert repeated.translation_placeholders == {"devices": "- Two"}
            moved = issues[("smartir", "yaml_imported")]
            assert moved.translation_placeholders == {"devices": "- One"}

    asyncio.run(run())


def test_emitters_that_hold_a_long_pause(tmp_path):
    """Those of ESPHome and Broadlink; a Tuya blaster rejects the signal."""

    async def run():
        async with home(tmp_path) as (hass, _):
            registry = er.async_get(hass)
            for platform, holds in (
                ("esphome", True),
                ("broadlink", True),
                ("mqtt", False),
                ("zha", False),
            ):
                emitter = registry.async_get_or_create("infrared", platform, "one")
                # By its entity id, as in YAML, and by its registry id.
                for target in (emitter.entity_id, emitter.id):
                    data = {"controller_type": "Infrared", "infrared_entity": target}
                    sender = controller.get_controller(hass, "Base64", data, 0)
                    assert sender._holds_long_pauses() is holds, (platform, target)
            data = {"controller_type": "Infrared", "infrared_entity": "infrared.gone"}
            assert not controller.get_controller(
                hass, "Base64", data, 0
            )._holds_long_pauses()

    asyncio.run(run())


def test_text_of_a_device_file_is_shown_as_it_is():
    """No link or picture of another site in the dialogs."""
    assert config_flow._plain("AR-REF3E (Remote)") == "AR-REF3E (Remote)"
    text = "![x](https://example.com/a.png) <b> [link](x) `y` *z* _w_ a|b"
    shown = config_flow._plain(text)
    # Every sign that Markdown reads has a backslash before it.
    for index, sign in enumerate(shown):
        if sign in "`*_[]<>|!":
            assert shown[index - 1] == "\\", shown
    assert shown.replace("\\", "") == text
