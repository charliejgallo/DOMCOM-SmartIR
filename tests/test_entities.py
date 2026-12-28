"""What the entities send for each setting, and the state they show after.

The devices are on a Broadlink, which takes the codes of the library as they
are, so that what goes out can be compared with the device file.

Skipped when Home Assistant is not installed.
"""

import asyncio
import contextlib
import json

import pytest

pytest.importorskip("homeassistant")

from homeassistant.setup import async_setup_component  # noqa: E402
from homeassistant.util.unit_system import (  # noqa: E402
    METRIC_SYSTEM,
    US_CUSTOMARY_SYSTEM,
)

from conftest import ROOT  # noqa: E402
from custom_components.smartir import library, smartir_entity  # noqa: E402
from custom_components.smartir.code_converter import encode_from_pulses  # noqa: E402
from test_platforms import BLASTER, BROADLINK, call, commands, device, home  # noqa: E402

SENSOR = "binary_sensor.power"
# One device of each platform and the state it shows when it is turned on.
DEVICES = [
    ("climate", 1832, "heat"),
    ("fan", 1040, "on"),
    ("media_player", 1020, "on"),
    ("light", 1000, "on"),
]


def on_broadlink(config_dir, platform, code, **config):
    """Run one entity that stays in YAML, where every option can be written."""
    return device(config_dir, platform, code, BROADLINK, unique_id=None, **config)


@contextlib.asynccontextmanager
async def climate_in(config_dir, units, code):
    """Run an air conditioner on a Home Assistant that uses those units."""
    async with home(config_dir) as (hass, calls):
        hass.config.units = units
        config = {
            "platform": "smartir",
            "name": "Test",
            "device_code": code,
            "delay": 0.001,
            "controller_data": BROADLINK,
        }
        assert await async_setup_component(hass, "climate", {"climate": [config]})
        await hass.async_block_till_done()
        yield hass, "climate.test", calls


def sent(calls):
    """Return the codes that went out, in order, and forget them."""
    codes = [code.removeprefix("b64:") for one in calls for code in one["command"]]
    calls.clear()
    return codes


def shown(state, *names):
    """Return some attributes of a state."""
    return tuple(state.attributes[name] for name in names)


def code_number(number):
    """Return a Broadlink code that is different for every number."""
    bits = [
        time for bit in f"{number:08b}" for time in (560, 1690 if bit == "1" else 560)
    ]
    return encode_from_pulses([9000, 4500, *bits, 560, 40000], "Base64")


def own_file(tmp_path, monkeypatch, platform, number, data):
    """Put a device file in custom_codes, which is read before the library."""
    base = tmp_path / "library"
    folder = base / "custom_codes" / platform
    folder.mkdir(parents=True)
    (base / "codes").symlink_to(ROOT / "codes")
    (folder / f"{number}.json").write_text(json.dumps(data), encoding="utf-8")
    monkeypatch.setattr(library, "BASE", base)


def checks(monkeypatch):
    """Keep the checks of the power sensor instead of waiting for them.

    Returns the list of (seconds, check) that are waiting.
    """
    waiting = []

    def later(_hass, seconds, check):
        entry = (seconds, check)
        waiting.append(entry)
        return lambda: entry in waiting and waiting.remove(entry)

    monkeypatch.setattr(smartir_entity, "async_call_later", later)
    return waiting


async def run_check(hass, waiting):
    """Let the time of the only check that is waiting go by."""
    ((_, check),) = waiting
    waiting.clear()
    check(None)
    await hass.async_block_till_done()


async def sensor(hass, value):
    """Change the power sensor."""
    hass.states.async_set(SENSOR, value)
    await hass.async_block_till_done()


# --- Climate ---------------------------------------------------------------


def test_climate_fan_swing_and_preset_send_their_cell(tmp_path):
    async def run():
        async with on_broadlink(tmp_path, "climate", 1706) as (hass, entity, calls):
            cool = commands("climate", 1706)["cool"]
            levels = ("preset_mode", "fan_mode", "swing_mode", "temperature")

            state = await call(hass, entity, "set_hvac_mode", hvac_mode="cool")
            assert state.state == "cool"
            assert shown(state, *levels) == ("normal", "auto", "on", 16)
            assert sent(calls) == [cool["normal"]["auto"]["on"]["16"]]

            state = await call(hass, entity, "set_fan_mode", fan_mode="high")
            assert shown(state, *levels) == ("normal", "high", "on", 16)
            assert sent(calls) == [cool["normal"]["high"]["on"]["16"]]

            state = await call(hass, entity, "set_swing_mode", swing_mode="off")
            assert shown(state, *levels) == ("normal", "high", "off", 16)
            assert sent(calls) == [cool["normal"]["high"]["off"]["16"]]

            state = await call(hass, entity, "set_temperature", temperature=24)
            assert shown(state, *levels) == ("normal", "high", "off", 24)
            assert sent(calls) == [cool["normal"]["high"]["off"]["24"]]

            state = await call(hass, entity, "set_fan_mode", fan_mode="auto")
            state = await call(hass, entity, "set_preset_mode", preset_mode="sleep")
            assert state.state == "cool"
            assert shown(state, *levels) == ("sleep", "auto", "off", 24)
            assert sent(calls)[-1] == cool["sleep"]["auto"]["off"]["24"]

    asyncio.run(run())


def test_climate_settings_changed_while_off_wait_for_it_to_turn_on(tmp_path):
    """No code of a setting goes out, and the next "on" uses them."""

    async def run():
        async with on_broadlink(tmp_path, "climate", 1706) as (hass, entity, calls):
            codes = commands("climate", 1706)

            state = await call(hass, entity, "set_fan_mode", fan_mode="medium")
            state = await call(hass, entity, "set_swing_mode", swing_mode="off")
            assert state.state == "off"
            assert shown(state, "fan_mode", "swing_mode") == ("medium", "off")
            assert set(sent(calls)) <= {codes["off"]}

            state = await call(hass, entity, "set_hvac_mode", hvac_mode="cool")
            assert state.state == "cool"
            assert sent(calls) == [codes["cool"]["normal"]["medium"]["off"]["16"]]

    asyncio.run(run())


def test_climate_level_missing_in_a_mode_uses_another_and_shows_it(tmp_path):
    """The file has no "auto" fan to ventilate, and only "low" to dry."""

    async def run():
        async with on_broadlink(tmp_path, "climate", 1706) as (hass, entity, calls):
            codes = commands("climate", 1706)
            assert "auto" not in codes["fan_only"]["normal"]
            assert list(codes["dry"]["normal"]) == ["low"]
            assert list(codes["cool"]["sleep"]) == ["auto"]
            assert "sleep" not in codes["dry"]

            state = await call(hass, entity, "set_hvac_mode", hvac_mode="fan_only")
            assert state.state == "fan_only"
            assert state.attributes["fan_mode"] == "low"
            assert sent(calls) == [codes["fan_only"]["normal"]["low"]["on"]["16"]]

            state = await call(hass, entity, "set_fan_mode", fan_mode="high")
            assert state.attributes["fan_mode"] == "high"
            assert sent(calls) == [codes["fan_only"]["normal"]["high"]["on"]["16"]]

            # The fan asked for does not exist with this preset.
            state = await call(hass, entity, "set_hvac_mode", hvac_mode="cool")
            state = await call(hass, entity, "set_preset_mode", preset_mode="sleep")
            assert shown(state, "preset_mode", "fan_mode") == ("sleep", "auto")
            assert sent(calls)[-1] == codes["cool"]["sleep"]["auto"]["on"]["16"]

            # Neither the preset nor the fan exist in this mode.
            state = await call(hass, entity, "set_hvac_mode", hvac_mode="dry")
            assert state.state == "dry"
            assert shown(state, "preset_mode", "fan_mode") == ("normal", "low")
            assert sent(calls) == [codes["dry"]["normal"]["low"]["on"]["16"]]

    asyncio.run(run())


def test_climate_temperature_missing_in_the_table_uses_the_closest(tmp_path):
    async def run():
        async with on_broadlink(tmp_path, "climate", 1085) as (hass, entity, calls):
            cool = commands("climate", 1085)["cool"]
            assert list(cool["mid"]) == ["18", "19", "25", "26", "28", "29", "30"]

            await call(hass, entity, "set_hvac_mode", hvac_mode="cool")
            state = await call(hass, entity, "set_fan_mode", fan_mode="mid")
            assert shown(state, "fan_mode", "temperature") == ("mid", 18)
            sent(calls)

            state = await call(hass, entity, "set_temperature", temperature=21)
            assert state.attributes["temperature"] == 19
            assert sent(calls) == [cool["mid"]["19"]]

            state = await call(hass, entity, "set_temperature", temperature=24)
            assert state.attributes["temperature"] == 25
            assert sent(calls) == [cool["mid"]["25"]]

            # The other fan speeds have the whole table.
            await call(hass, entity, "set_fan_mode", fan_mode="low")
            sent(calls)
            state = await call(hass, entity, "set_temperature", temperature=21)
            assert state.attributes["temperature"] == 21
            assert sent(calls) == [cool["low"]["21"]]

    asyncio.run(run())


def test_climate_off_code_of_the_mode_it_is_in(tmp_path):
    """Some remotes have one "off" to heat and another to cool."""

    async def run():
        async with device(tmp_path, "climate", 9305, BLASTER, unique_id=None) as (
            hass,
            entity,
            calls,
        ):
            codes = commands("climate", 9305)
            assert "off" not in codes
            assert codes["off_heat"] != codes["off_cool"]

            def last():
                code = json.loads(calls[-1]["payload"])["ir_code_to_send"]
                calls.clear()
                return code

            for mode in ("heat", "cool"):
                state = await call(hass, entity, "set_hvac_mode", hvac_mode=mode)
                assert state.state == mode
                calls.clear()
                assert (await call(hass, entity, "turn_off")).state == "off"
                assert last() == codes["off_" + mode]

    asyncio.run(run())


# --- Climate in the other unit ---------------------------------------------


def test_celsius_file_on_a_home_in_fahrenheit(tmp_path):
    """18 to 30 °C in steps of one are shown as 64 to 86 °F in steps of two."""

    async def run():
        async with climate_in(tmp_path, US_CUSTOMARY_SYSTEM, 1832) as (
            hass,
            entity,
            calls,
        ):
            cool = commands("climate", 1832)["cool"]["low"]
            limits = ("temperature_unit", "min_temp", "max_temp", "target_temp_step")
            state = hass.states.get(entity)
            assert shown(state, *limits) == ("°F", 64, 86, 2)
            assert state.attributes["temperature"] == 64

            for asked, celsius in ((72, "22"), (64, "18"), (86, "30"), (80, "27")):
                state = await call(
                    hass, entity, "set_temperature", temperature=asked, hvac_mode="cool"
                )
                assert state.state == "cool"
                assert state.attributes["temperature"] == asked
                assert sent(calls) == [cool[celsius]]

    asyncio.run(run())


def test_fahrenheit_file_on_a_home_in_celsius(tmp_path):
    """60 to 86 °F in steps of one are shown as 15.5 to 30 °C in steps of half."""

    async def run():
        async with climate_in(tmp_path, METRIC_SYSTEM, 3500) as (hass, entity, calls):
            codes = commands("climate", 3500)
            cool = codes["cool"]["low"]
            limits = ("temperature_unit", "min_temp", "max_temp", "target_temp_step")
            state = hass.states.get(entity)
            assert shown(state, *limits) == ("°C", 15.5, 30, 0.5)
            assert state.attributes["temperature"] == 15.5

            for asked, fahrenheit in ((22, "72"), (25, "77"), (15.5, "60"), (30, "86")):
                state = await call(
                    hass, entity, "set_temperature", temperature=asked, hvac_mode="cool"
                )
                assert state.state == "cool"
                assert state.attributes["temperature"] == asked
                # This remote has a key to turn on, pressed before the setting.
                assert sent(calls) == [codes["on"], cool[fahrenheit]]

            # 20.5 °C are 68.9 °F: the code of 69 °F, which are 20.6 °C.
            state = await call(hass, entity, "set_temperature", temperature=20.5)
            assert state.attributes["temperature"] == 20.5
            assert sent(calls)[-1] == cool["69"]

    asyncio.run(run())


@pytest.mark.parametrize(
    ("units", "code"),
    [
        (METRIC_SYSTEM, 3500),
        pytest.param(
            US_CUSTOMARY_SYSTEM,
            1832,
            marks=pytest.mark.xfail(
                strict=True,
                reason="climate.py temperature_limits(): a file in whole °C is"
                " offered in steps of 2 °F, and none of them is 25 °C (77 °F):"
                " 76 °F sends the code of 24 °C and 78 °F the one of 26 °C",
            ),
        ),
    ],
)
def test_every_temperature_of_the_file_can_be_chosen(tmp_path, units, code):
    """Going through the steps the card offers reaches every code."""

    async def run():
        async with climate_in(tmp_path, units, code) as (hass, entity, calls):
            cool = commands("climate", code)["cool"]["low"]
            state = hass.states.get(entity)
            temperature, highest, step = shown(
                state, "min_temp", "max_temp", "target_temp_step"
            )
            reached = set()
            while temperature <= highest:
                await call(
                    hass,
                    entity,
                    "set_temperature",
                    temperature=temperature,
                    hvac_mode="cool",
                )
                reached.add(sent(calls)[-1])
                temperature += step
            missing = [degrees for degrees in cool if cool[degrees] not in reached]
            assert not missing

    asyncio.run(run())


# --- Power sensor ------------------------------------------------------------


@pytest.mark.parametrize(("platform", "code", "on"), DEVICES)
def test_power_sensor_turns_the_entity_on_and_off(tmp_path, platform, code, on):
    """Somebody used the remote: the state follows and nothing is sent."""

    async def run():
        async with on_broadlink(tmp_path, platform, code, power_sensor=SENSOR) as (
            hass,
            entity,
            calls,
        ):
            assert hass.states.get(entity).state == "off"
            assert hass.states.get(entity).attributes["on_by_remote"] is False

            await sensor(hass, "on")
            assert hass.states.get(entity).state == on
            assert hass.states.get(entity).attributes["on_by_remote"] is True

            await sensor(hass, "off")
            assert hass.states.get(entity).state == "off"
            assert hass.states.get(entity).attributes["on_by_remote"] is False

            # A sensor that stops answering says nothing about the device.
            await sensor(hass, "on")
            await sensor(hass, "unavailable")
            assert hass.states.get(entity).state == on
            assert not calls

    asyncio.run(run())


def test_command_after_the_remote_makes_the_state_known_again(tmp_path):
    async def run():
        async with on_broadlink(tmp_path, "climate", 1832, power_sensor=SENSOR) as (
            hass,
            entity,
            calls,
        ):
            codes = commands("climate", 1832)
            await sensor(hass, "on")
            assert hass.states.get(entity).attributes["on_by_remote"] is True

            state = await call(hass, entity, "set_temperature", temperature=23)
            assert state.state == "heat"
            assert state.attributes["on_by_remote"] is False
            assert sent(calls) == [codes["heat"]["low"]["23"]]

    asyncio.run(run())


@pytest.mark.parametrize("restore", [True, False])
def test_power_sensor_on_shows_the_last_settings_only_if_asked(tmp_path, restore):
    """Without "power_sensor_restore_state" nobody knows how it was turned on."""

    async def run():
        async with on_broadlink(
            tmp_path,
            "climate",
            1832,
            power_sensor=SENSOR,
            power_sensor_restore_state=restore,
        ) as (hass, entity, calls):
            codes = commands("climate", 1832)
            await call(
                hass, entity, "set_temperature", temperature=23, hvac_mode="cool"
            )
            await call(hass, entity, "turn_off")
            await sensor(hass, "off")
            calls.clear()

            await sensor(hass, "on")
            state = hass.states.get(entity)
            assert state.attributes["on_by_remote"] is True
            assert not calls
            if restore:
                assert state.state == "cool"
                assert shown(state, "temperature", "fan_mode") == (23, "low")
            else:
                assert state.state == "on"
                assert shown(state, "temperature", "fan_mode") == (None, None)

            # A command from Home Assistant, and all of it is known again.
            state = await call(hass, entity, "set_fan_mode", fan_mode="high")
            assert state.state == "cool"
            assert shown(state, "temperature", "fan_mode") == (23, "high")
            assert sent(calls) == [codes["cool"]["high"]["23"]]

    asyncio.run(run())


@pytest.mark.parametrize(
    ("platform", "code", "on"),
    [
        *DEVICES[:3],
        pytest.param(
            *DEVICES[3],
            marks=pytest.mark.xfail(
                strict=True,
                reason="light.py async_turn_on() and async_turn_off() never call"
                " _async_power_sensor_check_schedule(), so the power_sensor_delay"
                " of docs/LIGHT.md does nothing for a light",
            ),
        ),
    ],
)
def test_power_sensor_that_does_not_follow_takes_the_state_back(
    tmp_path, monkeypatch, platform, code, on
):
    """The device did not see the code: after the delay the sensor is believed."""
    waiting = checks(monkeypatch)

    async def run():
        async with on_broadlink(
            tmp_path, platform, code, power_sensor=SENSOR, power_sensor_delay=3
        ) as (hass, entity, calls):
            assert (await call(hass, entity, "turn_on")).state == on
            assert calls
            assert [seconds for seconds, _ in waiting] == [3]

            await run_check(hass, waiting)
            assert hass.states.get(entity).state == "off"
            assert not waiting

    asyncio.run(run())


@pytest.mark.parametrize(("platform", "code", "on"), DEVICES[:3])
def test_power_sensor_that_follows_keeps_the_state(
    tmp_path, monkeypatch, platform, code, on
):
    waiting = checks(monkeypatch)

    async def run():
        async with on_broadlink(
            tmp_path, platform, code, power_sensor=SENSOR, power_sensor_delay=3
        ) as (hass, entity, _):
            assert (await call(hass, entity, "turn_on")).state == on
            await sensor(hass, "on")
            await run_check(hass, waiting)
            state = hass.states.get(entity)
            assert state.state == on
            # It was turned on from here, not with the remote.
            assert state.attributes["on_by_remote"] is False

            assert (await call(hass, entity, "turn_off")).state == "off"
            assert [seconds for seconds, _ in waiting] == [3]
            await sensor(hass, "off")
            await run_check(hass, waiting)
            assert hass.states.get(entity).state == "off"

    asyncio.run(run())


def test_power_sensor_still_on_after_turning_off_takes_the_state_back(
    tmp_path, monkeypatch
):
    waiting = checks(monkeypatch)

    async def run():
        async with on_broadlink(
            tmp_path, "climate", 1832, power_sensor=SENSOR, power_sensor_delay=3
        ) as (hass, entity, _):
            await call(hass, entity, "set_hvac_mode", hvac_mode="cool")
            await sensor(hass, "on")
            await run_check(hass, waiting)

            assert (await call(hass, entity, "turn_off")).state == "off"
            await run_check(hass, waiting)
            assert hass.states.get(entity).state == "cool"

    asyncio.run(run())


def test_power_sensor_that_is_unavailable_proves_nothing(tmp_path, monkeypatch):
    waiting = checks(monkeypatch)

    async def run():
        async with on_broadlink(
            tmp_path, "media_player", 1020, power_sensor=SENSOR, power_sensor_delay=3
        ) as (hass, entity, _):
            await sensor(hass, "unavailable")
            assert (await call(hass, entity, "turn_on")).state == "on"
            await run_check(hass, waiting)
            assert hass.states.get(entity).state == "on"

    asyncio.run(run())


def test_power_sensor_is_checked_once_and_only_after_a_change_of_power(
    tmp_path, monkeypatch
):
    waiting = checks(monkeypatch)

    async def run():
        async with on_broadlink(
            tmp_path, "climate", 1832, power_sensor=SENSOR, power_sensor_delay=3
        ) as (hass, entity, _):
            await call(hass, entity, "turn_on")
            (first,) = waiting
            # Off before the check of "on" arrives: that one is forgotten.
            await call(hass, entity, "turn_off")
            (second,) = waiting
            assert second is not first
            await run_check(hass, waiting)
            assert hass.states.get(entity).state == "off"

            await call(hass, entity, "turn_on")
            await sensor(hass, "on")
            await run_check(hass, waiting)
            # Already on: a change of temperature has nothing to check.
            await call(hass, entity, "set_temperature", temperature=25)
            assert not waiting

    asyncio.run(run())


# --- Fan ---------------------------------------------------------------------


@pytest.mark.parametrize(
    ("code", "speeds"),
    [
        (1040, {1: "low", 33: "low", 34: "medium", 66: "medium", 67: "high"}),
        (1000, {16: "lowest", 17: "low", 50: "mediumLow", 51: "medium", 100: "high"}),
    ],
)
def test_fan_percentage_picks_the_speed_of_the_file(tmp_path, code, speeds):
    async def run():
        async with on_broadlink(tmp_path, "fan", code) as (hass, entity, calls):
            codes = commands("fan", code)
            table = codes.get("default") or codes["forward"]
            names = list(table)
            for percentage, speed in speeds.items():
                state = await call(
                    hass, entity, "set_percentage", percentage=percentage
                )
                assert state.state == "on"
                assert state.attributes["speed"] == speed
                # The state shows the top of the range of that speed.
                top = (names.index(speed) + 1) * 100 // len(names)
                assert state.attributes["percentage"] == top
                assert sent(calls) == [table[speed]]

    asyncio.run(run())


def test_fan_turns_on_at_the_last_speed_and_off_with_its_code(tmp_path):
    async def run():
        async with on_broadlink(tmp_path, "fan", 1040) as (hass, entity, calls):
            codes = commands("fan", 1040)
            state = await call(hass, entity, "turn_on")
            assert (state.state, state.attributes["speed"]) == ("on", "low")
            assert sent(calls) == [codes["default"]["low"]]

            state = await call(hass, entity, "turn_on", percentage=100)
            assert state.attributes["percentage"] == 100
            assert sent(calls) == [codes["default"]["high"]]

            state = await call(hass, entity, "turn_off")
            assert state.state == "off"
            assert state.attributes["percentage"] == 0
            assert sent(calls) == [codes["off"]]

            state = await call(hass, entity, "turn_on")
            assert (state.state, state.attributes["speed"]) == ("on", "high")
            assert sent(calls) == [codes["default"]["high"]]

            # No speed is the same as off.
            state = await call(hass, entity, "set_percentage", percentage=0)
            assert state.state == "off"
            assert sent(calls) == [codes["off"]]

    asyncio.run(run())


def test_fan_direction_uses_the_codes_of_that_direction(tmp_path):
    async def run():
        async with on_broadlink(tmp_path, "fan", 1000) as (hass, entity, calls):
            codes = commands("fan", 1000)
            assert codes["forward"]["medium"] != codes["reverse"]["medium"]
            assert hass.states.get(entity).attributes["direction"] == "forward"

            state = await call(hass, entity, "set_percentage", percentage=51)
            assert shown(state, "speed", "direction") == ("medium", "forward")
            assert sent(calls) == [codes["forward"]["medium"]]

            state = await call(hass, entity, "set_direction", direction="reverse")
            assert state.state == "on"
            assert shown(state, "speed", "direction") == ("medium", "reverse")
            assert sent(calls) == [codes["reverse"]["medium"]]

            state = await call(hass, entity, "set_percentage", percentage=100)
            assert shown(state, "speed", "direction") == ("high", "reverse")
            assert sent(calls) == [codes["reverse"]["high"]]

            state = await call(hass, entity, "set_direction", direction="forward")
            assert shown(state, "speed", "direction") == ("high", "forward")
            assert sent(calls) == [codes["forward"]["high"]]

    asyncio.run(run())


def test_fan_direction_chosen_while_off_waits_for_it_to_turn_on(tmp_path):
    async def run():
        async with on_broadlink(tmp_path, "fan", 1000) as (hass, entity, calls):
            codes = commands("fan", 1000)
            state = await call(hass, entity, "set_direction", direction="reverse")
            assert state.state == "off"
            assert state.attributes["direction"] == "reverse"
            assert set(sent(calls)) <= {codes["off"]}

            state = await call(hass, entity, "turn_on")
            assert state.state == "on"
            assert sent(calls) == [codes["reverse"]["lowest"]]

    asyncio.run(run())


# --- Light -------------------------------------------------------------------


def test_light_brightness_in_steps(tmp_path):
    """The remote only has "brighter" and "dimmer": one press for each level."""

    async def run():
        async with on_broadlink(tmp_path, "light", 1020) as (hass, entity, calls):
            codes = commands("light", 1020)
            levels = [26, 51, 77, 102, 128, 153, 179, 204, 230, 255]
            brighten, dim = codes["brighten"], codes["dim"]
            assert brighten != dim

            state = await call(hass, entity, "turn_on")
            assert state.state == "on"
            # Not one of the levels: it starts next to the fourth, 102.
            assert state.attributes["brightness"] == 100
            assert sent(calls) == [codes["on"]]

            state = await call(hass, entity, "turn_on", brightness=179)
            assert state.attributes["brightness"] == 179
            assert sent(calls) == [brighten] * 3

            state = await call(hass, entity, "turn_on", brightness=128)
            assert state.attributes["brightness"] == 128
            assert sent(calls) == [dim] * 2

            # 140 is closer to 128 than to 153: nothing to do.
            state = await call(hass, entity, "turn_on", brightness=140)
            assert state.attributes["brightness"] == 128
            assert sent(calls) == []

            # To an end of the range it presses once per level of the file,
            # in case the light and Home Assistant do not agree.
            state = await call(hass, entity, "turn_on", brightness=255)
            assert state.attributes["brightness"] == 255
            assert sent(calls) == [brighten] * len(levels)

            state = await call(hass, entity, "turn_on", brightness=20)
            assert state.attributes["brightness"] == 26
            assert sent(calls) == [dim] * len(levels)

    asyncio.run(run())


def test_light_brightness_asked_when_turning_on(tmp_path):
    """First the code to turn on, then the steps."""

    async def run():
        async with on_broadlink(tmp_path, "light", 1020) as (hass, entity, calls):
            codes = commands("light", 1020)
            state = await call(hass, entity, "turn_on", brightness=128)
            assert state.state == "on"
            assert state.attributes["brightness"] == 128
            assert sent(calls) == [codes["on"], codes["brighten"]]

    asyncio.run(run())


def test_light_brightness_one_is_the_night_light(tmp_path):
    async def run():
        async with on_broadlink(tmp_path, "light", 1020) as (hass, entity, calls):
            codes = commands("light", 1020)
            await call(hass, entity, "turn_on")
            sent(calls)

            state = await call(hass, entity, "turn_on", brightness=1)
            assert state.state == "on"
            assert state.attributes["brightness"] == 1
            assert sent(calls) == [codes["night"]]

            # From there it counts the steps as if it were at the lowest level.
            state = await call(hass, entity, "turn_on", brightness=77)
            assert state.attributes["brightness"] == 77
            assert sent(calls) == [codes["brighten"]] * 2

    asyncio.run(run())


def test_light_colour_temperature_in_steps(tmp_path):
    """The remote only has "colder" and "warmer"."""

    async def run():
        async with on_broadlink(tmp_path, "light", 1000) as (hass, entity, calls):
            codes = commands("light", 1000)
            levels = [2700, 3122, 3544, 3967, 4389, 4811, 5233, 5656, 6078, 6500]
            colder, warmer = codes["colder"], codes["warmer"]
            assert colder != warmer

            state = await call(hass, entity, "turn_on")
            limits = ("min_color_temp_kelvin", "max_color_temp_kelvin")
            assert shown(state, *limits) == (2700, 6500)
            assert shown(state, "color_mode", "color_temp_kelvin") == (
                "color_temp",
                6500,
            )
            sent(calls)

            state = await call(hass, entity, "turn_on", color_temp_kelvin=5233)
            assert state.attributes["color_temp_kelvin"] == 5233
            assert sent(calls) == [warmer] * 3

            state = await call(hass, entity, "turn_on", color_temp_kelvin=6000)
            assert state.attributes["color_temp_kelvin"] == 6078
            assert sent(calls) == [colder] * 2

            state = await call(hass, entity, "turn_on", color_temp_kelvin=2700)
            assert state.attributes["color_temp_kelvin"] == 2700
            assert sent(calls) == [warmer] * len(levels)

            state = await call(hass, entity, "turn_on", color_temp_kelvin=6500)
            assert state.attributes["color_temp_kelvin"] == 6500
            assert sent(calls) == [colder] * len(levels)

            # Both at once: the colour first, and each with its own keys.
            state = await call(
                hass, entity, "turn_on", color_temp_kelvin=5656, brightness=128
            )
            assert shown(state, "color_temp_kelvin", "brightness") == (5656, 128)
            assert sent(calls) == [warmer] * 2 + [codes["brighten"]]

    asyncio.run(run())


def test_light_colour_temperature_with_a_code_for_each(tmp_path):
    async def run():
        async with on_broadlink(tmp_path, "light", 3012) as (hass, entity, calls):
            codes = commands("light", 3012)
            warm, cold = (
                codes["colorTemperature"]["3000"],
                codes["colorTemperature"]["6500"],
            )
            assert warm != cold
            assert "colder" not in codes

            state = await call(hass, entity, "turn_on")
            assert state.attributes["color_temp_kelvin"] == 6500
            sent(calls)

            state = await call(hass, entity, "turn_on", color_temp_kelvin=3000)
            assert state.attributes["color_temp_kelvin"] == 3000
            assert sent(calls) == [warm]

            # The closest one that has a code.
            state = await call(hass, entity, "turn_on", color_temp_kelvin=5000)
            assert state.attributes["color_temp_kelvin"] == 6500
            assert sent(calls) == [cold]

    asyncio.run(run())


def test_light_brightness_with_a_code_for_each(tmp_path, monkeypatch):
    """One press reaches the level, even when the file also has the steps."""
    data = json.loads((ROOT / "codes/light/1020.json").read_text(encoding="utf-8"))
    levels = data["brightness"]
    data["commands"]["brightness"] = {
        str(level): code_number(level) for level in levels
    }
    own_file(tmp_path, monkeypatch, "light", 9020, data)

    async def run():
        async with on_broadlink(tmp_path, "light", 9020) as (hass, entity, calls):
            await call(hass, entity, "turn_on")
            sent(calls)

            for asked, level in ((128, 128), (255, 255), (140, 128), (20, 26)):
                state = await call(hass, entity, "turn_on", brightness=asked)
                assert state.attributes["brightness"] == level
                assert sent(calls) == [code_number(level)]

            state = await call(hass, entity, "turn_on", brightness=1)
            assert state.attributes["brightness"] == 1
            assert sent(calls) == [data["commands"]["night"]]

    asyncio.run(run())


# --- Media player ------------------------------------------------------------


def test_media_player_keys_send_their_code(tmp_path):
    async def run():
        async with on_broadlink(tmp_path, "media_player", 1060) as (
            hass,
            entity,
            calls,
        ):
            codes = commands("media_player", 1060)
            assert (await call(hass, entity, "turn_on")).state == "on"
            assert sent(calls) == [codes["on"]]

            keys = {
                "volume_up": "volumeUp",
                "volume_down": "volumeDown",
                "media_next_track": "nextChannel",
                "media_previous_track": "previousChannel",
            }
            assert len({codes[key] for key in keys.values()} | {codes["mute"]}) == 5
            for service, key in keys.items():
                assert (await call(hass, entity, service)).state == "on"
                assert sent(calls) == [codes[key]]

            state = await call(hass, entity, "volume_mute", is_volume_muted=True)
            assert state.state == "on"
            assert sent(calls) == [codes["mute"]]

            assert (await call(hass, entity, "turn_off")).state == "off"
            assert sent(calls) == [codes["off"]]

    asyncio.run(run())


def test_media_player_power_key_is_not_pressed_twice(tmp_path):
    """One key turns this television on and off: again would undo it."""

    async def run():
        async with on_broadlink(tmp_path, "media_player", 1020) as (
            hass,
            entity,
            calls,
        ):
            codes = commands("media_player", 1020)
            assert codes["on"] == codes["off"]

            assert (await call(hass, entity, "turn_on")).state == "on"
            assert sent(calls) == [codes["on"]]
            assert (await call(hass, entity, "turn_on")).state == "on"
            assert sent(calls) == []

            assert (await call(hass, entity, "turn_off")).state == "off"
            assert sent(calls) == [codes["off"]]
            assert (await call(hass, entity, "turn_off")).state == "off"
            assert sent(calls) == []

    asyncio.run(run())


def test_media_player_source_sends_its_codes(tmp_path):
    """One code, or all the codes of a source that needs several, in order."""

    async def run():
        async with on_broadlink(tmp_path, "media_player", 1020) as (
            hass,
            entity,
            calls,
        ):
            sources = commands("media_player", 1020)["sources"]
            listed = hass.states.get(entity).attributes["source_list"]
            assert listed == list(sources)
            await call(hass, entity, "turn_on")
            sent(calls)

            state = await call(hass, entity, "select_source", source="Input")
            assert state.state == "on"
            assert sent(calls) == [sources["Input"]]

            first, second = sources["Channel 10"]
            assert first != second
            await call(hass, entity, "select_source", source="Channel 10")
            assert sent(calls) == [first, second]

    asyncio.run(run())


@pytest.mark.xfail(
    strict=True,
    reason="media_player.py async_select_source() sets the source after"
    " _send_command() has written the state, so the state shows the source"
    " chosen before this one until something else changes",
)
def test_media_player_shows_the_source_just_chosen(tmp_path):
    async def run():
        async with on_broadlink(tmp_path, "media_player", 1020) as (
            hass,
            entity,
            _,
        ):
            await call(hass, entity, "turn_on")
            state = await call(hass, entity, "select_source", source="Input")
            assert state.attributes.get("source") == "Input"
            state = await call(hass, entity, "select_source", source="Channel 3")
            assert state.attributes.get("source") == "Channel 3"

    asyncio.run(run())


@pytest.mark.xfail(
    strict=True,
    reason="media_player.py async_select_source() keeps the source it was asked"
    " for even when _send_command() found no code for it and sent nothing",
)
def test_media_player_does_not_show_a_source_it_could_not_choose(tmp_path):
    async def run():
        async with on_broadlink(
            tmp_path, "media_player", 1020, source_names={"Channel 10": None}
        ) as (hass, entity, calls):
            await call(hass, entity, "turn_on")
            await call(hass, entity, "select_source", source="Input")
            sent(calls)
            await call(hass, entity, "select_source", source="Channel 10")
            assert sent(calls) == []
            # Any key, so that the state is written again.
            state = await call(hass, entity, "volume_up")
            assert state.attributes["source"] == "Input"

    asyncio.run(run())


def test_media_player_channel_number_sends_its_digits(tmp_path):
    async def run():
        async with on_broadlink(tmp_path, "media_player", 1020) as (
            hass,
            entity,
            calls,
        ):
            codes = commands("media_player", 1020)
            sources = codes["sources"]

            async def play(kind, channel):
                return await call(
                    hass,
                    entity,
                    "play_media",
                    media_content_type=kind,
                    media_content_id=channel,
                )

            # It turns the television on to change the channel.
            state = await play("channel", "7")
            assert state.state == "on"
            assert state.attributes["source"] == "Channel 7"
            assert sent(calls) == [codes["on"], sources["Channel 7"]]

            state = await play("channel", "150")
            assert state.attributes["source"] == "Channel 150"
            assert sent(calls) == [
                sources["Channel 1"],
                sources["Channel 5"],
                sources["Channel 0"],
            ]

            # Only channel numbers can be played: nothing goes out, and the
            # next key, which writes the state again, still shows the channel.
            for kind, channel in (("channel", "BBC"), ("music", "7")):
                await play(kind, channel)
                assert sent(calls) == []
                state = await call(hass, entity, "volume_up")
                assert state.attributes["source"] == "Channel 150"
                assert sent(calls) == [codes["volumeUp"]]

    asyncio.run(run())


def test_media_player_source_names_rename_and_hide(tmp_path):
    async def run():
        async with on_broadlink(
            tmp_path,
            "media_player",
            1020,
            source_names={"Input": "Console", "Channel 10": None, "Radio": "FM"},
        ) as (hass, entity, calls):
            sources = commands("media_player", 1020)["sources"]
            listed = hass.states.get(entity).attributes["source_list"]
            assert "Console" in listed
            # "Radio" is not in the file: it is neither renamed nor added.
            assert not {"Input", "Channel 10", "Radio", "FM"} & set(listed)
            assert len(listed) == len(sources) - 1
            await call(hass, entity, "turn_on")
            sent(calls)

            await call(hass, entity, "select_source", source="Console")
            assert sent(calls) == [sources["Input"]]

            # Neither the old name nor a hidden source send anything.
            for gone in ("Input", "Channel 10"):
                await call(hass, entity, "select_source", source=gone)
                assert sent(calls) == []

            # The digits are still there to play a channel.
            await call(
                hass,
                entity,
                "play_media",
                media_content_type="channel",
                media_content_id="10",
            )
            assert sent(calls) == [sources["Channel 1"], sources["Channel 0"]]

    asyncio.run(run())
