"""Common configuration and behaviour of the SmartIR entities."""

import asyncio
import logging

import voluptuous as vol
from homeassistant.core import HomeAssistant, Event, EventStateChangedData, callback
from homeassistant.const import (
    CONF_NAME,
    STATE_OFF,
    STATE_ON,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
)
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_track_state_change_event, async_call_later
import homeassistant.helpers.config_validation as cv
from homeassistant.helpers.typing import ConfigType

from . import library
from .device_data import DeviceData
from .controller import get_controller, get_controller_schema

_LOGGER = logging.getLogger(__name__)

DEFAULT_DELAY = 0.5
DEFAULT_POWER_SENSOR_DELAY = 10

CONF_DEVICE_INFO = "device_info"
CONF_UNIQUE_ID = "unique_id"
CONF_DEVICE_CODE = "device_code"
CONF_CONTROLLER_DATA = "controller_data"
CONF_DELAY = "delay"
CONF_POWER_SENSOR = "power_sensor"
CONF_POWER_SENSOR_DELAY = "power_sensor_delay"
CONF_POWER_SENSOR_RESTORE_STATE = "power_sensor_restore_state"

PLATFORM_SCHEMA = cv.PLATFORM_SCHEMA.extend(
    {
        vol.Optional(CONF_UNIQUE_ID): cv.string,
        vol.Required(CONF_DEVICE_CODE): cv.positive_int,
        vol.Required(CONF_CONTROLLER_DATA): get_controller_schema(vol, cv),
        vol.Optional(CONF_DELAY, default=DEFAULT_DELAY): cv.positive_float,
        vol.Optional(CONF_POWER_SENSOR): cv.entity_id,
        vol.Optional(
            CONF_POWER_SENSOR_DELAY, default=DEFAULT_POWER_SENSOR_DELAY
        ): cv.positive_int,
        vol.Optional(CONF_POWER_SENSOR_RESTORE_STATE, default=True): cv.boolean,
    }
)


def send_failed(err: Exception) -> HomeAssistantError:
    """Return the error to raise when a signal could not be sent.

    Raised from the service call, it reaches the interface and the automation
    that asked for it. The entity keeps the state it had.
    """
    _LOGGER.error("The signal could not be sent: %r", err)
    return HomeAssistantError(
        translation_domain="smartir",
        translation_key="send_failed",
        translation_placeholders={"error": str(err) or repr(err)},
    )


async def load_device_data_file(config, device_class, check_data, hass):
    """Load and validate the JSON file of the configured device code.

    ``custom_codes`` is looked up before the ``codes`` shipped with SmartIR.
    Returns None when the file is missing or invalid.
    """
    code = config.get(CONF_DEVICE_CODE)
    path, device_data = await hass.async_add_executor_job(
        library.read_device, device_class, code
    )
    if path is None:
        _LOGGER.error(
            "The %s device JSON file '%s.json' does not exist!", device_class, code
        )
        return None

    _LOGGER.debug("Loaded %s device JSON file '%s'.", device_class, path)
    if await DeviceData.check_file(path.name, device_data, device_class, check_data):
        return device_data
    return None


class SmartIR:
    """Mixin with the state, power sensor and controller handling.

    It must come first in the bases of every SmartIR entity, so that its
    properties win over the defaults of the Home Assistant entity classes.
    """

    _attr_should_poll = False
    _attr_assumed_state = True

    def __init__(self, hass: HomeAssistant, config: ConfigType, device_data):
        """Initialize the common attributes and the controller."""
        _LOGGER.debug(
            "SmartIR init started for device %s supported models %s",
            config.get(CONF_NAME),
            device_data["supportedModels"],
        )
        self.hass = hass
        self._support_flags = 0
        self._unique_id = config.get(CONF_UNIQUE_ID)
        self._name = config.get(CONF_NAME)
        # Devices added from the interface; the entity takes the device's name.
        self._attr_device_info = config.get(CONF_DEVICE_INFO)
        self._attr_has_entity_name = self._attr_device_info is not None
        self._device_code = config.get(CONF_DEVICE_CODE)
        self._controller_data = config.get(CONF_CONTROLLER_DATA)
        self._delay = config.get(CONF_DELAY)
        self._power_sensor = config.get(CONF_POWER_SENSOR)
        self._power_sensor_delay = config.get(CONF_POWER_SENSOR_DELAY)
        self._power_sensor_restore_state = config.get(CONF_POWER_SENSOR_RESTORE_STATE)

        self._state = STATE_OFF
        self._on_by_remote = False
        self._power_sensor_check_expect = None
        self._power_sensor_check_cancel = None

        self._manufacturer = device_data["manufacturer"]
        self._supported_models = device_data["supportedModels"]
        self._supported_controller = device_data["supportedController"]
        self._commands_encoding = device_data["commandsEncoding"]
        self._commands = device_data["commands"]

        # Init exclusive lock for sending IR commands
        self._temp_lock = asyncio.Lock()

        # Init the IR/RF controller
        self._controller = get_controller(
            self.hass,
            self._commands_encoding,
            self._controller_data,
            self._delay,
        )

    async def async_added_to_hass(self):
        """Restore the last state and follow the power sensor."""
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()

        if last_state is not None and last_state.state not in (
            STATE_UNAVAILABLE,
            STATE_UNKNOWN,
        ):
            if last_state.state == STATE_OFF:
                self._state = STATE_OFF
            else:
                self._state = STATE_ON

            if self._power_sensor:
                self._on_by_remote = last_state.attributes.get("on_by_remote", False)

        if self._power_sensor:
            self.async_on_remove(
                async_track_state_change_event(
                    self.hass, self._power_sensor, self._async_power_sensor_changed
                )
            )
            self.async_on_remove(self._async_power_sensor_check_cancel)

    async def _async_update_hvac_action(self):
        """Update the running action; only climate devices have one."""

    async def _async_power_sensor_changed(
        self, event: Event[EventStateChangedData]
    ) -> None:
        """Handle power sensor changes."""
        old_state = event.data["old_state"]
        new_state = event.data["new_state"]
        if new_state is None:
            return

        if old_state is not None and new_state.state == old_state.state:
            return

        if new_state.state == STATE_ON and self._state != STATE_ON:
            self._state = STATE_ON
            self._on_by_remote = True
            await self._async_update_hvac_action()
        elif new_state.state == STATE_OFF:
            self._on_by_remote = False
            if self._state != STATE_OFF:
                self._state = STATE_OFF
                await self._async_update_hvac_action()
        self.async_write_ha_state()

    @callback
    def _async_power_sensor_check_cancel(self):
        """Cancel the scheduled power sensor check, if any."""
        if self._power_sensor_check_cancel:
            self._power_sensor_check_cancel()
            self._power_sensor_check_cancel = None
            self._power_sensor_check_expect = None

    @callback
    def _async_power_sensor_check_schedule(self, state):
        """Check later that the power sensor agrees with the requested state."""
        self._async_power_sensor_check_cancel()

        @callback
        def _async_power_sensor_check(*_):
            self._power_sensor_check_cancel = None
            expected_state = self._power_sensor_check_expect
            self._power_sensor_check_expect = None
            current_state = getattr(
                self.hass.states.get(self._power_sensor), "state", None
            )
            _LOGGER.debug(
                "Executing power sensor check for expected state '%s', current state '%s'.",
                expected_state,
                current_state,
            )

            if (
                expected_state in [STATE_ON, STATE_OFF]
                and current_state in [STATE_ON, STATE_OFF]
                and expected_state != current_state
            ):
                self._state = current_state
                _LOGGER.debug(
                    "Power sensor check failed, reverted device state to '%s'.",
                    self._state,
                )
                self.async_write_ha_state()

        self._power_sensor_check_expect = state
        self._power_sensor_check_cancel = async_call_later(
            self.hass, self._power_sensor_delay, _async_power_sensor_check
        )
        _LOGGER.debug("Scheduled power sensor check for '%s' state", state)

    @property
    def unique_id(self):
        """Return a unique ID."""
        return self._unique_id

    @property
    def name(self):
        """Return the name of the device."""
        return self._name

    @property
    def state(self):
        """Return the current state."""
        return self._state

    @property
    def supported_features(self):
        """Return the supported features."""
        return self._support_flags
