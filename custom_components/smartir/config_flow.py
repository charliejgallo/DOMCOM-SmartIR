"""Adding and editing devices from the Home Assistant interface."""

import asyncio
import logging
import re
from typing import Any

import voluptuous as vol

from homeassistant.components.infrared import (
    DOMAIN as INFRARED_DOMAIN,
    async_get_emitters,
    async_get_receivers,
    async_subscribe_receiver,
)
from homeassistant.config_entries import ConfigFlow, OptionsFlowWithReload
from homeassistant.const import CONF_DEVICE_CLASS, CONF_NAME
from homeassistant.core import callback
from homeassistant.data_entry_flow import section
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import (
    area_registry as ar,
    config_validation as cv,
    entity_registry as er,
)
from homeassistant.helpers.selector import (
    BooleanSelector,
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    ObjectSelector,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
)
from homeassistant.helpers.translation import async_get_translations

from . import code_converter, library, recognize, trial
from .climate import (
    CONF_HIDDEN_MODES,
    CONF_MAX_TEMP,
    CONF_MIN_TEMP,
    temperature_limits,
)
from .controller import get_controller, get_controller_schema
from .controller_const import (
    BROADLINK_CONTROLLER,
    CONTROLLER_CONF,
    CONTROLLER_NATIVE_ENCODING,
    ESPHOME_CONTROLLER,
    INFRARED_CONTROLLER,
    LOOKIN_CONTROLLER,
    MQTT_CONTROLLER,
    UFOR11_CONTROLLER,
    XIAOMI_CONTROLLER,
    ZHA_CONTROLLER,
)
from .entry import (
    CONF_DEVICE_TYPE,
    CONF_HUMIDITY_SENSOR,
    CONF_TEMPERATURE_SENSOR,
    DOMAIN,
    ENTITY_CONTROLLER_KEYS,
    ENTITY_SETTINGS,
    async_load_device,
    entity_area,
    suggest_sensors,
    to_entity_ids,
    to_stored,
)
from .smartir_entity import (
    CONF_CONTROLLER_DATA,
    CONF_DELAY,
    CONF_DEVICE_CODE,
    CONF_POWER_SENSOR,
    CONF_POWER_SENSOR_DELAY,
    CONF_POWER_SENSOR_RESTORE_STATE,
    CONF_UNIQUE_ID,
    DEFAULT_DELAY,
    DEFAULT_POWER_SENSOR_DELAY,
)
from .yaml_import import async_find_emitter

_LOGGER = logging.getLogger(__name__)

CLIMATE = "climate"
MEDIA_PLAYER = "media_player"
DEVICE_TYPES = [CLIMATE, MEDIA_PLAYER, "fan", "light"]

CONF_ADVANCED = "advanced"
CONF_MANUAL = "manual"
CONF_MANUFACTURER = "manufacturer"
CONF_RECEIVER = "receiver"
CONF_MODES = "modes"
CONF_SOURCE_NAMES = "source_names"

# How long to wait for the remote; the blasters stop learning by then.
CAPTURE_SECONDS = 30

# Settings that do not hold an entity.
OTHER_SETTINGS = (
    CONF_DELAY,
    CONF_POWER_SENSOR_DELAY,
    CONF_POWER_SENSOR_RESTORE_STATE,
    CONF_DEVICE_CLASS,
    CONF_SOURCE_NAMES,
)

CONTROLLER_TYPE = CONTROLLER_CONF["CONTROLLER_TYPE"]
INFRARED_ENTITY = CONTROLLER_CONF["INFRARED_ENTITY"]


def _number(minimum: float, step: float, unit: str | None = None) -> NumberSelector:
    config = NumberSelectorConfig(min=minimum, step=step, mode=NumberSelectorMode.BOX)
    if unit:
        config["unit_of_measurement"] = unit
    return NumberSelector(config)


def _dropdown(options: list, key: str | None = None) -> SelectSelector:
    config = SelectSelectorConfig(options=options, mode=SelectSelectorMode.DROPDOWN)
    if key:
        config["translation_key"] = key
    return SelectSelector(config)


REMOTE = EntitySelector(EntitySelectorConfig(domain="remote"))
WHOLE = _number(0, 1)
# The fields of each transmitter; the ones marked False may be left empty.
CONTROLLER_FIELDS = {
    BROADLINK_CONTROLLER: {
        "REMOTE_ENTITY": (REMOTE, True),
        "NUM_REPEATS": (WHOLE, False),
        "DELAY_SECS": (_number(0, 0.1, "s"), False),
    },
    XIAOMI_CONTROLLER: {"REMOTE_ENTITY": (REMOTE, True)},
    MQTT_CONTROLLER: {"MQTT_TOPIC": (TextSelector(), True)},
    UFOR11_CONTROLLER: {"MQTT_TOPIC": (TextSelector(), True)},
    LOOKIN_CONTROLLER: {"REMOTE_HOST": (TextSelector(), True)},
    ESPHOME_CONTROLLER: {"ESPHOME_SERVICE": (TextSelector(), True)},
    ZHA_CONTROLLER: {
        "ZHA_IEEE": (TextSelector(), True),
        "ZHA_ENDPOINT_ID": (WHOLE, True),
        "ZHA_CLUSTER_ID": (WHOLE, True),
        "ZHA_CLUSTER_TYPE": (TextSelector(), True),
        "ZHA_COMMAND": (WHOLE, True),
        "ZHA_COMMAND_TYPE": (TextSelector(), True),
    },
}
WHOLE_NUMBERS = {
    CONTROLLER_CONF[key]
    for fields in CONTROLLER_FIELDS.values()
    for key, (selector, _) in fields.items()
    if selector is WHOLE
}


def _whole(values: dict, keys) -> dict:
    """Undo the floats the number fields return."""
    return {key: int(value) if key in keys else value for key, value in values.items()}


def _plain(text: str) -> str:
    """Return a text of a device file so that it is shown as it is.

    The dialogs take Markdown: without this, a file could put a link or load
    a picture from another site in them.
    """
    return re.sub(r"([\\`*_\[\]<>|!])", r"\\\1", str(text))


def _first_command(commands) -> Any:
    """Return any one of the codes of a device file."""
    if isinstance(commands, dict):
        commands = list(commands.values())
    if isinstance(commands, list):
        return next(
            (found for item in commands if (found := _first_command(item))), None
        )
    return commands


def _can_send(device_data: dict, controller: str) -> bool:
    """Whether the codes of a file can go out through a transmitter.

    Radio codes, for instance, only work with the Broadlink they were learned
    with, and some Xiaomi and MQTT files hold formats of their own.
    """
    encoding = device_data["commandsEncoding"]
    if controller in (MQTT_CONTROLLER, XIAOMI_CONTROLLER):
        return True
    command = _first_command(device_data["commands"])
    try:
        if controller in (INFRARED_CONTROLLER, ESPHOME_CONTROLLER):
            # They take the timings: a code in the same format as theirs is
            # not converted, so it has to be read to know that it can be.
            return bool(code_converter.decode_to_pulses(command, encoding))
        code_converter.convert(
            command, encoding, CONTROLLER_NATIVE_ENCODING[controller]
        )
    except Exception:  # noqa: BLE001 - whatever the reason, it cannot be sent
        return False
    return True


class DeviceSteps:
    """The steps shared by adding a device and by editing it.

    ``_values`` collects the settings. Choosing the transmitter ends in
    ``_async_controller_done``, and choosing the code, once tried, in
    ``_async_code_done``.
    """

    _device_type: str
    _values: dict[str, Any]
    _controller_type: str
    _manufacturer: str
    _error = ""
    # The toggle of RC5 and RC6 remotes, which changes with every press.
    _toggle = 0

    # Recognising the remote: the signals that some device file holds, and the
    # files that hold most of them.
    _receiver: str
    _signals: tuple[recognize.Signature, ...] = ()
    _matches: tuple[recognize.Match, ...] = ()
    _capture: asyncio.Task | None = None
    # The codes to go through in the trial, instead of the manufacturer's.
    _candidates: tuple[library.DeviceFile, ...] = ()

    # --- Transmitter ---------------------------------------------------------

    async def async_step_emitter(self, user_input=None):
        """Choose one of the infrared emitters Home Assistant knows."""
        emitters = async_get_emitters(self.hass)
        if not emitters:
            return await self.async_step_controller()

        errors = {}
        if user_input is not None:
            if user_input.get(CONF_MANUAL):
                return await self.async_step_controller()
            if emitter := user_input.get(INFRARED_ENTITY):
                return await self._async_set_controller(
                    {CONTROLLER_TYPE: INFRARED_CONTROLLER, INFRARED_ENTITY: emitter},
                    "emitter",
                )
            errors[INFRARED_ENTITY] = "emitter_required"

        schema = vol.Schema(
            {
                vol.Optional(INFRARED_ENTITY): EntitySelector(
                    EntitySelectorConfig(
                        domain=INFRARED_DOMAIN, include_entities=emitters
                    )
                ),
                vol.Optional(CONF_MANUAL, default=False): BooleanSelector(),
            }
        )
        return self.async_show_form(
            step_id="emitter",
            last_step=False,
            data_schema=self.add_suggested_values_to_schema(
                schema, user_input or self._current_controller()
            ),
            errors=errors,
        )

    async def async_step_controller(self, user_input=None):
        """Choose the kind of transmitter, to configure it by hand."""
        if user_input is not None:
            self._controller_type = user_input[CONTROLLER_TYPE]
            return await self.async_step_controller_data()
        return self.async_show_form(
            step_id="controller",
            last_step=False,
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(
                    {
                        vol.Required(CONTROLLER_TYPE): _dropdown(
                            [
                                SelectOptionDict(value=name, label=name)
                                for name in CONTROLLER_FIELDS
                            ]
                        )
                    }
                ),
                self._current_controller(),
            ),
        )

    async def async_step_controller_data(self, user_input=None):
        """Fill in the settings of a transmitter configured by hand."""
        errors = {}
        if user_input is not None:
            data = {
                CONTROLLER_TYPE: self._controller_type,
                **_whole(user_input, WHOLE_NUMBERS),
            }
            try:
                get_controller_schema(vol, cv)(data)
            except vol.Invalid:
                errors["base"] = "invalid_controller"
            else:
                return await self._async_set_controller(data, "controller_data")

        schema = vol.Schema(
            {
                (vol.Required if required else vol.Optional)(
                    CONTROLLER_CONF[key]
                ): selector
                for key, (selector, required) in CONTROLLER_FIELDS[
                    self._controller_type
                ].items()
            }
        )
        return self.async_show_form(
            step_id="controller_data",
            last_step=False,
            data_schema=self.add_suggested_values_to_schema(
                schema, user_input or self._current_controller()
            ),
            description_placeholders={"controller": self._controller_type},
            errors=errors,
        )

    def _current_controller(self) -> dict:
        return to_entity_ids(
            self.hass,
            self._values.get(CONF_CONTROLLER_DATA, {}),
            ENTITY_CONTROLLER_KEYS,
        )

    async def _async_set_controller(self, data: dict, step_id: str):
        """Keep the transmitter, if it can send the code already chosen."""
        code = self._values.get(CONF_DEVICE_CODE)
        if code is not None:
            device_data = await async_load_device(self.hass, self._device_type, code)
            if device_data and not _can_send(device_data, data[CONTROLLER_TYPE]):
                return self.async_abort(reason="incompatible_code")
        self._values[CONF_CONTROLLER_DATA] = to_stored(
            self.hass, data, ENTITY_CONTROLLER_KEYS
        )
        return await self._async_controller_done()

    # --- Code ----------------------------------------------------------------

    async def async_step_code_source(self, user_input=None):
        """Choose how to look for the code."""
        self._candidates = ()
        self._signals = ()
        self._matches = ()
        options = ["manufacturer", "code"]
        if async_get_receivers(self.hass):
            options.insert(0, "recognize")
        return self.async_show_menu(step_id="code_source", menu_options=options)

    async def _async_library(self) -> list[library.DeviceFile]:
        return await self.hass.async_add_executor_job(
            library.list_devices, self._device_type
        )

    async def async_step_manufacturer(self, user_input=None):
        """Choose the manufacturer."""
        names = list(
            dict.fromkeys(file.manufacturer for file in await self._async_library())
        )
        errors = {}
        if user_input is not None:
            text = user_input.get(CONF_MANUFACTURER, "").strip().lower()
            if found := next((name for name in names if name.lower() == text), None):
                self._manufacturer = found
                return await self.async_step_model()
            errors[CONF_MANUFACTURER] = "manufacturer_required"
        # Accepting custom values is what gives the list a search box. It is
        # optional so that the first manufacturer does not come preselected.
        selector = SelectSelector(
            SelectSelectorConfig(
                options=names, mode=SelectSelectorMode.DROPDOWN, custom_value=True
            )
        )
        return self.async_show_form(
            step_id="manufacturer",
            last_step=False,
            data_schema=vol.Schema({vol.Optional(CONF_MANUFACTURER): selector}),
            errors=errors,
        )

    async def async_step_model(self, user_input=None):
        """Choose one of the codes of the manufacturer."""
        errors = {}
        if user_input is not None:
            if not (error := await self._async_check_code(user_input)):
                return await self.async_step_test()
            errors[CONF_DEVICE_CODE] = error
        options = [
            SelectOptionDict(value=file.code, label=file.label)
            for file in await self._async_library()
            if file.manufacturer == self._manufacturer
        ]
        return self.async_show_form(
            step_id="model",
            last_step=False,
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema({vol.Required(CONF_DEVICE_CODE): _dropdown(options)}),
                user_input,
            ),
            description_placeholders={"manufacturer": self._manufacturer},
            errors=errors,
        )

    async def async_step_code(self, user_input=None):
        """Type the number of a code, also one of the user's own."""
        errors = {}
        if user_input is not None:
            if not (error := await self._async_check_code(user_input)):
                return await self.async_step_test()
            errors[CONF_DEVICE_CODE] = error
        current = self._values.get(CONF_DEVICE_CODE)
        return self.async_show_form(
            step_id="code",
            last_step=False,
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema({vol.Required(CONF_DEVICE_CODE): TextSelector()}),
                user_input or ({CONF_DEVICE_CODE: str(current)} if current else {}),
            ),
            errors=errors,
        )

    async def _async_check_code(self, user_input: dict) -> str | None:
        """Keep the code if it works with the transmitter, or return the error."""
        text = user_input[CONF_DEVICE_CODE].strip()
        if not (text.isascii() and text.isdigit()):
            return "code_not_a_number"
        code = int(text)
        path, _ = await self.hass.async_add_executor_job(
            library.read_device, self._device_type, code
        )
        if path is None:
            return "code_not_found"
        device_data = await async_load_device(self.hass, self._device_type, code)
        if device_data is None:
            return "code_invalid"
        controller = self._values[CONF_CONTROLLER_DATA][CONTROLLER_TYPE]
        if not _can_send(device_data, controller):
            return "code_incompatible"
        self._values[CONF_DEVICE_CODE] = code
        return None

    # --- Recognising the remote ----------------------------------------------

    async def async_step_recognize(self, user_input=None):
        """Choose the receiver, unless the emitter has one of its own."""
        receivers = async_get_receivers(self.hass)
        if user_input is not None:
            self._receiver = user_input[CONF_RECEIVER]
            return await self.async_step_recognize_again()
        registry = er.async_get(self.hass)
        emitter = registry.async_get(
            self._current_controller().get(INFRARED_ENTITY) or ""
        )
        if emitter and emitter.device_id:
            for receiver in receivers:
                entity = registry.async_get(receiver)
                if entity and entity.device_id == emitter.device_id:
                    self._receiver = receiver
                    return await self.async_step_recognize_again()
        return self.async_show_form(
            step_id="recognize",
            last_step=False,
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_RECEIVER): EntitySelector(
                        EntitySelectorConfig(
                            domain=INFRARED_DOMAIN, include_entities=receivers
                        )
                    )
                }
            ),
        )

    async def async_step_recognize_again(self, user_input=None):
        """Wait for a signal of the remote."""
        self._capture = self.hass.async_create_task(
            self._async_capture(), "smartir capture"
        )
        return await self.async_step_recognize_listen()

    async def async_step_recognize_listen(self, user_input=None):
        """Show that it is listening until the signal comes or time runs out."""
        if not self._capture.done():
            return self.async_show_progress(
                step_id="recognize_listen",
                progress_action="listen",
                progress_task=self._capture,
            )
        return self.async_show_progress_done(next_step_id=self._capture.result())

    async def _async_capture(self) -> str:
        """Receive a signal and look for it; returns the step to show next."""
        received = asyncio.Queue()
        try:
            unsubscribe = async_subscribe_receiver(
                self.hass, self._receiver, received.put_nowait
            )
        except HomeAssistantError as err:
            self._error = str(err)
            return "recognize_failed"
        outcome = "recognize_silent"
        bits = None
        try:
            async with asyncio.timeout(CAPTURE_SECONDS):
                await self._async_start_learning()
                while bits is None:
                    signal = await received.get()
                    bits = recognize.signature([abs(t) for t in signal.timings])
                    outcome = "recognize_unreadable"
        except TimeoutError:
            return outcome
        except HomeAssistantError as err:
            self._error = str(err)
            return "recognize_failed"
        finally:
            unsubscribe()

        signals = (*(known for known in self._signals if known != bits), bits)
        found = await self.hass.async_add_executor_job(
            recognize.search, self._device_type, list(signals)
        )
        controller = self._values[CONF_CONTROLLER_DATA][CONTROLLER_TYPE]
        matches = []
        for match in found:
            device_data = await async_load_device(
                self.hass, self._device_type, int(match.file.code)
            )
            if device_data and _can_send(device_data, controller):
                matches.append(match)
        if not any(match.commands[-1] is not None for match in matches):
            return "recognize_unknown"
        self._signals = signals
        self._matches = tuple(m for m in matches if m.hits == matches[0].hits)
        return "recognize_found"

    async def _async_start_learning(self) -> None:
        """Press the button that makes the receiver listen, if it has one."""
        registry = er.async_get(self.hass)
        receiver = registry.async_get(self._receiver)
        if not receiver or not receiver.device_id:
            return
        buttons = [
            entity.entity_id
            for entity in er.async_entries_for_device(registry, receiver.device_id)
            if entity.domain == "button" and "learn" in entity.unique_id.lower()
        ]
        if len(buttons) == 1:
            await self.hass.services.async_call(
                "button", "press", {"entity_id": buttons[0]}, blocking=True
            )

    def _show_recognized(self, step_id: str):
        options = ["recognize_again", "code_source"]
        if self._matches:
            options.insert(0, "recognize_choose")
        return self.async_show_menu(
            step_id=step_id,
            menu_options=options,
            description_placeholders={
                "count": str(len(self._matches)),
                "signals": str(len(self._signals)),
                "error": self._error,
            },
        )

    async def async_step_recognize_found(self, user_input=None):
        """Tell how many codes hold the signals."""
        return self._show_recognized("recognize_found")

    async def async_step_recognize_unknown(self, user_input=None):
        """Tell that no code holds the last signal."""
        return self._show_recognized("recognize_unknown")

    async def async_step_recognize_silent(self, user_input=None):
        """Tell that nothing was received."""
        return self._show_recognized("recognize_silent")

    async def async_step_recognize_unreadable(self, user_input=None):
        """Tell that the signal could not be read."""
        return self._show_recognized("recognize_unreadable")

    async def async_step_recognize_failed(self, user_input=None):
        """Tell that the receiver does not work."""
        return self._show_recognized("recognize_failed")

    async def async_step_recognize_choose(self, user_input=None):
        """Choose one of the codes that hold the signals."""
        errors = {}
        if user_input is not None:
            if not (error := await self._async_check_code(user_input)):
                self._candidates = tuple(match.file for match in self._matches)
                return await self.async_step_test()
            errors[CONF_DEVICE_CODE] = error
        options = [
            SelectOptionDict(
                value=match.file.code,
                label=f"{match.commands[-1] or '—'} → "
                f"{match.file.manufacturer} {match.file.label}",
            )
            for match in self._matches
        ]
        return self.async_show_form(
            step_id="recognize_choose",
            last_step=False,
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema({vol.Required(CONF_DEVICE_CODE): _dropdown(options)}),
                user_input or {CONF_DEVICE_CODE: options[0]["value"]},
            ),
            errors=errors,
        )

    # --- Trial ---------------------------------------------------------------

    async def async_step_test(self, user_input=None):
        """Offer to try the code before saving it."""
        return await self._async_show_test("test")

    async def _async_show_test(self, step_id: str):
        """Show the trial menu; the step tells what happened with the last one."""
        code = self._values[CONF_DEVICE_CODE]
        siblings = await self._async_siblings()
        current = next((file for file in siblings if file.code == str(code)), None)
        device_data = await async_load_device(self.hass, self._device_type, code)
        if current is None or device_data is None:
            # The file of the code is gone or has errors: choose another.
            return await self.async_step_code_source()
        options = ["test_on", "test_off", "accept"]
        if len(siblings) > 1:
            options.append("test_next")
        return self.async_show_menu(
            step_id=step_id,
            menu_options=[*options, "code_source"],
            description_placeholders={
                "code": _plain(current.label),
                "manufacturer": _plain(current.manufacturer),
                "position": str(siblings.index(current) + 1),
                "total": str(len(siblings)),
                "settings": _plain(
                    trial.on_commands(self._device_type, device_data)[1]
                ),
                "error": self._error,
            },
        )

    async def _async_siblings(self) -> list[library.DeviceFile]:
        """Return the recognised codes, or those of the same manufacturer."""
        code = str(self._values[CONF_DEVICE_CODE])
        if any(file.code == code for file in self._candidates):
            return list(self._candidates)
        files = await self._async_library()
        manufacturer = next(
            (file.manufacturer for file in files if file.code == code), None
        )
        return [file for file in files if file.manufacturer == manufacturer]

    async def async_step_test_sent(self, user_input=None):
        """Show the menu again after sending."""
        return await self._async_show_test("test_sent")

    async def async_step_test_missing(self, user_input=None):
        """Show the menu again when the file has no such signal."""
        return await self._async_show_test("test_missing")

    async def async_step_test_failed(self, user_input=None):
        """Show the menu again after an error."""
        return await self._async_show_test("test_failed")

    async def async_step_test_on(self, user_input=None):
        """Turn the device on."""
        return await self._async_try(turn_on=True)

    async def async_step_test_off(self, user_input=None):
        """Turn the device off."""
        return await self._async_try(turn_on=False)

    async def _async_try(self, *, turn_on: bool):
        device_data = await async_load_device(
            self.hass, self._device_type, self._values[CONF_DEVICE_CODE]
        )
        if turn_on:
            commands, _ = trial.on_commands(self._device_type, device_data)
        else:
            commands = trial.off_commands(device_data)
        if not commands:
            return await self._async_show_test("test_missing")
        try:
            delay = self._values.get(CONF_DELAY, DEFAULT_DELAY)
            controller = get_controller(
                self.hass,
                device_data["commandsEncoding"],
                to_entity_ids(
                    self.hass,
                    self._values[CONF_CONTROLLER_DATA],
                    ENTITY_CONTROLLER_KEYS,
                ),
                delay,
            )
            # Each press builds its transmitter anew: go on where the last was.
            controller.toggle = self._toggle
            for index, command in enumerate(commands):
                if index:
                    await asyncio.sleep(delay)
                await controller.send(command)
            self._toggle = controller.toggle
        except Exception as err:  # noqa: BLE001 - each transmitter has its own
            _LOGGER.warning("The trial signal could not be sent: %r", err)
            self._error = str(err) or repr(err)
            return await self._async_show_test("test_failed")
        return await self._async_show_test("test_sent")

    async def async_step_test_next(self, user_input=None):
        """Go on to the next code that can be sent."""
        siblings = [file.code for file in await self._async_siblings()]
        start = siblings.index(str(self._values[CONF_DEVICE_CODE])) + 1
        controller = self._values[CONF_CONTROLLER_DATA][CONTROLLER_TYPE]
        for code in siblings[start:] + siblings[: start - 1]:
            device_data = await async_load_device(
                self.hass, self._device_type, int(code)
            )
            if device_data and _can_send(device_data, controller):
                self._values[CONF_DEVICE_CODE] = int(code)
                break
        return await self._async_show_test("test")

    async def async_step_accept(self, user_input=None):
        """Keep the code."""
        return await self._async_code_done()

    # --- Other settings ------------------------------------------------------

    async def _async_climate_fields(self) -> dict:
        """Return the fields that narrow down what an air conditioner shows.

        Many codes hold more than the equipment does, such as heating.
        """
        device_data = await self._async_device_data()
        modes = device_data["operationModes"]
        hidden = self._values.get(CONF_HIDDEN_MODES, ())
        unit = self.hass.config.units.temperature_unit
        _, step, lowest, highest = temperature_limits(device_data, unit)
        limits = (
            self._values.get(CONF_MIN_TEMP, lowest),
            self._values.get(CONF_MAX_TEMP, highest),
        )
        if not lowest <= limits[0] < limits[1] <= highest:
            limits = (lowest, highest)
        degrees = NumberSelector(
            NumberSelectorConfig(
                min=lowest,
                max=highest,
                step=step,
                mode=NumberSelectorMode.BOX,
                unit_of_measurement=unit,
            )
        )
        shown = [mode for mode in modes if mode not in hidden] or modes
        return {
            vol.Required(CONF_MODES, default=shown): SelectSelector(
                SelectSelectorConfig(
                    options=modes,
                    multiple=True,
                    mode=SelectSelectorMode.LIST,
                    translation_key="hvac_mode",
                )
            ),
            vol.Required(CONF_MIN_TEMP, default=limits[0]): degrees,
            vol.Required(CONF_MAX_TEMP, default=limits[1]): degrees,
        }

    async def _async_device_data(self) -> dict:
        return await async_load_device(
            self.hass, self._device_type, self._values[CONF_DEVICE_CODE]
        )

    async def _async_keep_climate(self, values: dict) -> str | None:
        """Turn the fields into settings, only for what differs from the code."""
        device_data = await self._async_device_data()
        shown = values.pop(CONF_MODES)
        limits = (values.pop(CONF_MIN_TEMP), values.pop(CONF_MAX_TEMP))
        if not shown:
            return "modes_required"
        if limits[0] >= limits[1]:
            return "invalid_temperatures"
        unit = self.hass.config.units.temperature_unit
        _, _, lowest, highest = temperature_limits(device_data, unit)
        for key in (CONF_HIDDEN_MODES, CONF_MIN_TEMP, CONF_MAX_TEMP):
            self._values.pop(key, None)
        modes = device_data["operationModes"]
        if hidden := [mode for mode in modes if mode not in shown]:
            values[CONF_HIDDEN_MODES] = hidden
        if limits[0] != lowest:
            values[CONF_MIN_TEMP] = limits[0]
        if limits[1] != highest:
            values[CONF_MAX_TEMP] = limits[1]
        return None

    async def _async_settings_fields(self) -> dict:
        """Return the fields of the settings of this kind of device."""
        fields = {}
        if self._device_type == CLIMATE:
            for key, device_class in (
                (CONF_TEMPERATURE_SENSOR, "temperature"),
                (CONF_HUMIDITY_SENSOR, "humidity"),
            ):
                fields[vol.Optional(key)] = EntitySelector(
                    EntitySelectorConfig(domain="sensor", device_class=device_class)
                )
        if self._device_type == MEDIA_PLAYER:
            classes = ["tv", "speaker", "receiver"]
            # YAML accepts any other.
            if (current := self._values.get(CONF_DEVICE_CLASS, "tv")) not in classes:
                classes.append(current)
            fields[vol.Required(CONF_DEVICE_CLASS, default="tv")] = _dropdown(
                classes, "media_player_class"
            )
        fields[vol.Optional(CONF_POWER_SENSOR)] = EntitySelector(
            EntitySelectorConfig(domain=["binary_sensor", "input_boolean", "switch"])
        )

        advanced = {}
        if self._device_type == CLIMATE:
            advanced |= await self._async_climate_fields()
        advanced |= {
            vol.Required(CONF_DELAY, default=DEFAULT_DELAY): _number(0, 0.1, "s"),
            vol.Required(
                CONF_POWER_SENSOR_DELAY, default=DEFAULT_POWER_SENSOR_DELAY
            ): _number(0, 1, "s"),
            vol.Required(
                CONF_POWER_SENSOR_RESTORE_STATE, default=True
            ): BooleanSelector(),
        }
        if self._device_type == MEDIA_PLAYER:
            advanced[vol.Optional(CONF_SOURCE_NAMES)] = ObjectSelector()
        fields[vol.Required(CONF_ADVANCED)] = section(
            vol.Schema(advanced), {"collapsed": True}
        )
        return fields

    async def _async_keep_settings(self, user_input: dict) -> dict[str, str]:
        """Keep the settings; a field left empty removes the old value."""
        values = {**user_input, **user_input[CONF_ADVANCED]}
        del values[CONF_ADVANCED]
        if not isinstance(values.get(CONF_SOURCE_NAMES) or {}, dict):
            return {"base": "invalid_source_names"}
        if self._device_type == CLIMATE:
            if error := await self._async_keep_climate(values):
                return {"base": error}
        for key in (*ENTITY_SETTINGS, CONF_SOURCE_NAMES):
            self._values.pop(key, None)
            if not values.get(key):
                values.pop(key, None)
        self._values.update(
            to_stored(
                self.hass, _whole(values, (CONF_POWER_SENSOR_DELAY,)), ENTITY_SETTINGS
            )
        )
        return {}


class SmartIRConfigFlow(DeviceSteps, ConfigFlow, domain=DOMAIN):
    """Add a device."""

    VERSION = 1

    def __init__(self) -> None:
        """Start without settings."""
        self._values = {}

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Return the flow that edits a device."""
        return SmartIROptionsFlow(config_entry)

    async def async_step_user(self, user_input=None):
        """Choose the kind of device."""
        return self.async_show_menu(step_id="user", menu_options=DEVICE_TYPES)

    async def async_step_import(self, import_data):
        """Move a device from YAML, keeping its identity and its settings."""
        self._device_type = import_data[CONF_DEVICE_TYPE]
        unique_id = import_data[CONF_UNIQUE_ID]
        await self.async_set_unique_id(f"{self._device_type}.{unique_id}")
        self._abort_if_unique_id_configured()

        code = import_data[CONF_DEVICE_CODE]
        device_data = await async_load_device(self.hass, self._device_type, code)
        if device_data is None:
            return self.async_abort(reason="invalid_code")

        title = import_data[CONF_NAME]
        registry = er.async_get(self.hass)
        entity_id = registry.async_get_entity_id(self._device_type, DOMAIN, unique_id)
        renamed = bool(entity_id and registry.async_get(entity_id).name)
        if renamed:
            # Renamed in the interface: that name is now the one of the device.
            title = registry.async_get(entity_id).name

        settings = {
            key: import_data[key]
            for key in (*ENTITY_SETTINGS, *OTHER_SETTINGS)
            if import_data.get(key) is not None
        }
        controller = await async_find_emitter(
            self.hass, dict(import_data[CONF_CONTROLLER_DATA]), device_data
        )
        if renamed:
            # Only now, with nothing left that can fail before the entry is made.
            registry.async_update_entity(entity_id, name=None)
        return self.async_create_entry(
            title=title,
            data={CONF_DEVICE_TYPE: self._device_type, CONF_UNIQUE_ID: unique_id},
            options={
                **to_stored(self.hass, settings, ENTITY_SETTINGS),
                CONF_DEVICE_CODE: code,
                CONF_CONTROLLER_DATA: to_stored(
                    self.hass, controller, ENTITY_CONTROLLER_KEYS
                ),
            },
        )

    async def _async_start(self, device_type: str):
        self._device_type = device_type
        return await self.async_step_emitter()

    async def async_step_climate(self, user_input=None):
        """Add an air conditioner."""
        return await self._async_start(CLIMATE)

    async def async_step_media_player(self, user_input=None):
        """Add a TV or an audio device."""
        return await self._async_start(MEDIA_PLAYER)

    async def async_step_fan(self, user_input=None):
        """Add a fan."""
        return await self._async_start("fan")

    async def async_step_light(self, user_input=None):
        """Add a light."""
        return await self._async_start("light")

    async def _async_controller_done(self):
        return await self.async_step_code_source()

    async def _async_code_done(self):
        return await self.async_step_details()

    async def async_step_details(self, user_input=None):
        """Name the device and choose its sensors."""
        errors = {}
        if user_input is not None:
            values = dict(user_input)
            if not (name := values.pop(CONF_NAME).strip()):
                errors[CONF_NAME] = "name_required"
            elif not (errors := await self._async_keep_settings(values)):
                return self.async_create_entry(
                    title=name,
                    data={CONF_DEVICE_TYPE: self._device_type},
                    options=self._values,
                )

        emitter = self._current_controller().get(INFRARED_ENTITY)
        suggested = {CONF_NAME: await self._async_suggested_name(emitter)}
        if self._device_type == CLIMATE:
            suggested |= suggest_sensors(self.hass, emitter)
        return self.async_show_form(
            step_id="details",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(
                    {
                        vol.Required(CONF_NAME): TextSelector(),
                        **await self._async_settings_fields(),
                    }
                ),
                user_input or suggested,
            ),
            errors=errors,
        )

    async def _async_suggested_name(self, emitter: str | None) -> str:
        """Return the kind of device, with the area of the emitter."""
        texts = await async_get_translations(
            self.hass, self.hass.config.language, "config", {DOMAIN}
        )
        name = texts[
            f"component.{DOMAIN}.config.step.user.menu_options.{self._device_type}"
        ]
        area_id = entity_area(self.hass, emitter)
        area = ar.async_get(self.hass).async_get_area(area_id) if area_id else None
        return f"{name} {area.name}" if area else name


class SmartIROptionsFlow(DeviceSteps, OptionsFlowWithReload):
    """Edit a device."""

    def __init__(self, config_entry) -> None:
        """Start from the current settings."""
        self._device_type = config_entry.data[CONF_DEVICE_TYPE]
        self._values = dict(config_entry.options)

    async def async_step_init(self, user_input=None):
        """Choose what to change."""
        if await self._async_device_data() is None:
            return await self.async_step_missing_code()
        return self.async_show_menu(
            step_id="init", menu_options=["settings", "code_source", "emitter"]
        )

    async def async_step_missing_code(self, user_input=None):
        """Tell that the file of the code is gone: only another can be chosen."""
        return self.async_show_menu(
            step_id="missing_code",
            menu_options=["code_source"],
            description_placeholders={"code": str(self._values[CONF_DEVICE_CODE])},
        )

    async def _async_controller_done(self):
        return await self.async_step_test()

    async def _async_code_done(self):
        return self.async_create_entry(data=self._values)

    async def async_step_settings(self, user_input=None):
        """Change the sensors and the advanced settings."""
        errors = {}
        if user_input is not None:
            if not (errors := await self._async_keep_settings(user_input)):
                return self.async_create_entry(data=self._values)
        current = to_entity_ids(self.hass, self._values, ENTITY_SETTINGS)
        return self.async_show_form(
            step_id="settings",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(await self._async_settings_fields()),
                user_input or {**current, CONF_ADVANCED: current},
            ),
            errors=errors,
        )
