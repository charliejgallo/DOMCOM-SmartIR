"""SmartIR media player platform."""

import asyncio
import logging

import voluptuous as vol

from homeassistant.components.media_player import MediaPlayerEntity
from homeassistant.components.media_player.const import (
    MediaPlayerEntityFeature,
    MediaType,
)
from homeassistant.const import CONF_NAME, STATE_OFF, STATE_ON
from homeassistant.core import HomeAssistant
import homeassistant.helpers.config_validation as cv
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.helpers.typing import ConfigType
from .entry import entry_config
from .smartir_entity import (
    PLATFORM_SCHEMA,
    SmartIR,
    load_device_data_file,
    send_failed,
)
from .yaml_import import async_import_yaml

_LOGGER = logging.getLogger(__name__)

DEFAULT_NAME = "SmartIR Media Player"
DEFAULT_DEVICE_CLASS = "tv"

CONF_SOURCE_NAMES = "source_names"
CONF_DEVICE_CLASS = "device_class"

PLATFORM_SCHEMA = PLATFORM_SCHEMA.extend(
    {
        vol.Optional(CONF_NAME, default=DEFAULT_NAME): cv.string,
        vol.Optional(CONF_SOURCE_NAMES): dict,
        vol.Optional(CONF_DEVICE_CLASS, default=DEFAULT_DEVICE_CLASS): cv.string,
    }
)


async def async_setup_platform(
    hass: HomeAssistant, config: ConfigType, async_add_entities, discovery_info=None
):
    """Set up the IR Media Player platform."""
    _LOGGER.debug("Setting up the SmartIR media player platform")
    if await async_import_yaml(hass, "media_player", config):
        return
    if not (
        device_data := await load_device_data_file(
            config,
            "media_player",
            {},
            hass,
        )
    ):
        _LOGGER.error("SmartIR media player device data init failed!")
        return

    async_add_entities([SmartIRMediaPlayer(hass, config, device_data)])


async def async_setup_entry(hass: HomeAssistant, entry, async_add_entities):
    """Set up a device added from the interface."""
    async_add_entities(
        [SmartIRMediaPlayer(hass, entry_config(hass, entry), entry.runtime_data)]
    )


class SmartIRMediaPlayer(SmartIR, MediaPlayerEntity, RestoreEntity):
    """A media player controlled by infrared codes."""

    def __init__(self, hass: HomeAssistant, config: ConfigType, device_data):
        # Initialize SmartIR device
        SmartIR.__init__(self, hass, config, device_data)

        self._device_class = config.get(CONF_DEVICE_CLASS)

        self._sources_list = []
        self._source = None
        self._support_flags = MediaPlayerEntityFeature(0)

        # Supported features
        if "off" in self._commands and self._commands["off"] is not None:
            self._support_flags = (
                self._support_flags | MediaPlayerEntityFeature.TURN_OFF
            )

        if "on" in self._commands and self._commands["on"] is not None:
            self._support_flags = self._support_flags | MediaPlayerEntityFeature.TURN_ON

        if (
            "previousChannel" in self._commands
            and self._commands["previousChannel"] is not None
        ):
            self._support_flags = (
                self._support_flags | MediaPlayerEntityFeature.PREVIOUS_TRACK
            )

        if (
            "nextChannel" in self._commands
            and self._commands["nextChannel"] is not None
        ):
            self._support_flags = (
                self._support_flags | MediaPlayerEntityFeature.NEXT_TRACK
            )

        if (
            "volumeDown" in self._commands and self._commands["volumeDown"] is not None
        ) or ("volumeUp" in self._commands and self._commands["volumeUp"] is not None):
            self._support_flags = (
                self._support_flags | MediaPlayerEntityFeature.VOLUME_STEP
            )

        if "mute" in self._commands and self._commands["mute"] is not None:
            self._support_flags = (
                self._support_flags | MediaPlayerEntityFeature.VOLUME_MUTE
            )

        if "sources" in self._commands and self._commands["sources"] is not None:
            self._support_flags = (
                self._support_flags
                | MediaPlayerEntityFeature.SELECT_SOURCE
                | MediaPlayerEntityFeature.PLAY_MEDIA
            )

            for source, new_name in config.get(CONF_SOURCE_NAMES, {}).items():
                if source in self._commands["sources"]:
                    if new_name is not None:
                        self._commands["sources"][new_name] = self._commands["sources"][
                            source
                        ]

                    del self._commands["sources"][source]

            # Sources list
            for key in self._commands["sources"]:
                self._sources_list.append(key)

    @property
    def device_class(self):
        """Return the device_class of the media player."""
        return self._device_class

    @property
    def media_title(self):
        """Return the title of current playing media."""
        return None

    @property
    def media_content_type(self):
        """Content type of current playing media."""
        return MediaType.CHANNEL

    @property
    def source_list(self):
        """Return the available sources."""
        return self._sources_list

    @property
    def source(self):
        """Return the selected source."""
        if self._on_by_remote and not self._power_sensor_restore_state:
            return None
        else:
            return self._source

    @property
    def extra_state_attributes(self):
        """Platform specific attributes."""
        return {
            "on_by_remote": self._on_by_remote,
            "device_code": self._device_code,
            "manufacturer": self._manufacturer,
            "supported_models": self._supported_models,
            "supported_controller": self._supported_controller,
            "commands_encoding": self._commands_encoding,
        }

    async def async_turn_off(self):
        """Turn the media player off."""
        await self._send_command(STATE_OFF, [])

    async def async_turn_on(self):
        """Turn the media player on."""
        await self._send_command(STATE_ON, [])

    async def async_media_previous_track(self):
        """Send previous track command."""
        await self._send_command(self._state, [["previousChannel"]])

    async def async_media_next_track(self):
        """Send next track command."""
        await self._send_command(self._state, [["nextChannel"]])

    async def async_volume_down(self):
        """Turn volume down for media player."""
        await self._send_command(self._state, [["volumeDown"]])

    async def async_volume_up(self):
        """Turn volume up for media player."""
        await self._send_command(self._state, [["volumeUp"]])

    async def async_mute_volume(self, mute):
        """Mute the volume."""
        await self._send_command(self._state, [["mute"]])

    async def async_select_source(self, source):
        """Select channel from source."""
        await self._send_command(self._state, [["sources", source]], source)

    async def async_play_media(self, media_type, media_id, **kwargs):
        """Support channel change through play_media service."""
        if media_type != MediaType.CHANNEL:
            _LOGGER.error("invalid media type")
            return
        if not media_id.isdigit():
            _LOGGER.error("media_id must be a channel number")
            return

        commands = []
        for digit in media_id:
            commands.append(["sources", "Channel {}".format(digit)])
        await self._send_command(STATE_ON, commands, "Channel {}".format(media_id))

    async def _send_command(self, state, commands, source=None):
        """Send the power code when needed and then the codes of the keys.

        ``commands`` are paths into the device file. A key pressed without a
        change of power state must not send the power code: with the device
        assumed off, a volume key used to send "off" instead of the volume.
        ``source`` is what the device shows once all of them went out.
        """
        async with self._temp_lock:
            send_power = not commands or state != self._state

            if self._power_sensor and self._state != state:
                self._async_power_sensor_check_schedule(state)

            try:
                if not send_power:
                    pass
                elif state == STATE_OFF:
                    if "off" in self._commands.keys() and isinstance(
                        self._commands["off"], str
                    ):
                        if (
                            "on" in self._commands.keys()
                            and isinstance(self._commands["on"], str)
                            and self._commands["on"] == self._commands["off"]
                            and self._state == STATE_OFF
                        ):
                            # prevent to resend 'off' command if same as 'on' and device is already off
                            _LOGGER.debug(
                                "As 'on' and 'off' commands are identical and device is already in requested '%s' state, skipping sending '%s' command",
                                self._state,
                                "off",
                            )
                        else:
                            _LOGGER.debug("Found 'off' operation mode command.")
                            await self._controller.send(self._commands["off"])
                            await asyncio.sleep(self._delay)
                    else:
                        _LOGGER.error("Missing device IR code for 'off' mode.")
                        return
                else:
                    if "on" in self._commands.keys() and isinstance(
                        self._commands["on"], str
                    ):
                        if (
                            "off" in self._commands.keys()
                            and isinstance(self._commands["off"], str)
                            and self._commands["off"] == self._commands["on"]
                            and self._state == STATE_ON
                        ):
                            # prevent to resend 'on' command if same as 'off' and device is already on
                            _LOGGER.debug(
                                "As 'on' and 'off' commands are identical and device is already in requested '%s' state, skipping sending '%s' command",
                                self._state,
                                "on",
                            )
                        else:
                            # if on code is not present, the on bit can be still set later in the all operation/fan codes
                            _LOGGER.debug("Found 'on' operation mode command.")
                            await self._controller.send(self._commands["on"])
                            await asyncio.sleep(self._delay)

                for keys in commands:
                    data = self._commands
                    for idx in range(len(keys)):
                        if not (isinstance(data, dict) and keys[idx] in data):
                            _LOGGER.error(
                                "Missing device IR code for '%s' command.",
                                keys[idx],
                            )
                            return
                        elif idx + 1 == len(keys):
                            if not isinstance(data[keys[idx]], (str, list)):
                                _LOGGER.error(
                                    "Missing device IR code for '%s' command.",
                                    keys[idx],
                                )
                                return
                            else:
                                await self._controller.send(data[keys[idx]])
                                await asyncio.sleep(self._delay)
                        elif isinstance(data[keys[idx]], dict):
                            data = data[keys[idx]]
                        else:
                            _LOGGER.error(
                                "Missing device IR code for '%s' command.",
                                keys[idx],
                            )
                            return

                self._state = state
                self._on_by_remote = False
                if source is not None:
                    self._source = source
                self.async_write_ha_state()

            except Exception as err:
                raise send_failed(err) from err
