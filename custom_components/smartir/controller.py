"""IR transmitters supported by SmartIR."""

from abc import ABC, abstractmethod
import asyncio
import functools
import ipaddress
import json
import re
from urllib.parse import quote

from infrared_protocols.commands import Command as InfraredCommand
import requests

from homeassistant.components.infrared import async_send_command
from homeassistant.const import ATTR_ENTITY_ID
from homeassistant.helpers import entity_registry as er

from . import code_converter, philips
from .code_converter import ENC_PRONTO, ENC_RAW
from .controller_const import (
    BROADLINK_CONTROLLER,
    XIAOMI_CONTROLLER,
    MQTT_CONTROLLER,
    LOOKIN_CONTROLLER,
    ESPHOME_CONTROLLER,
    ZHA_CONTROLLER,
    UFOR11_CONTROLLER,
    INFRARED_CONTROLLER,
    CONTROLLER_NATIVE_ENCODING,
    CONTROLLER_CONF,
)

LOOKIN_TIMEOUT = 10
# What a LOOKin takes in each of its two formats: numbers, or hexadecimal words.
LOOKIN_FORMATS = {
    "raw": re.compile(r"[\d\s,;+\-.]+"),
    "prontohex": re.compile(r"[\dA-Fa-f\s]+"),
}


def get_controller(hass, encoding, controller_data, delay):
    """Return a controller for the configured physical device.

    The transmitter comes from the configuration's ``controller_type``;
    ``encoding`` is the format the codes are stored in inside the device file.
    The two are independent: any stored encoding is converted to the
    controller's native format at send time. ``delay`` is the pause, in seconds,
    between the codes of a command that holds several.
    """
    controllers = {
        BROADLINK_CONTROLLER: BroadlinkController,
        XIAOMI_CONTROLLER: XiaomiController,
        MQTT_CONTROLLER: MQTTController,
        LOOKIN_CONTROLLER: LookinController,
        ESPHOME_CONTROLLER: ESPHomeController,
        ZHA_CONTROLLER: ZHAController,
        UFOR11_CONTROLLER: UFOR11Controller,
        INFRARED_CONTROLLER: InfraredController,
    }

    controller = controller_data[CONTROLLER_CONF["CONTROLLER_TYPE"]]
    if controller not in controllers:
        raise ValueError("The controller '%s' is not supported." % controller)

    return controllers[controller](hass, controller, encoding, controller_data, delay)


def get_controller_schema(vol, cv):
    """Return a controller schema."""
    schema = vol.Any(
        vol.Schema(
            {
                vol.Required(CONTROLLER_CONF["CONTROLLER_TYPE"]): vol.Equal(
                    INFRARED_CONTROLLER
                ),
                vol.Required(CONTROLLER_CONF["INFRARED_ENTITY"]): cv.entity_id_or_uuid,
            }
        ),
        vol.Schema(
            {
                vol.Required(CONTROLLER_CONF["CONTROLLER_TYPE"]): vol.Equal(
                    BROADLINK_CONTROLLER
                ),
                vol.Required(CONTROLLER_CONF["REMOTE_ENTITY"]): cv.entity_id,
                vol.Optional(CONTROLLER_CONF["NUM_REPEATS"]): cv.positive_int,
                vol.Optional(CONTROLLER_CONF["DELAY_SECS"]): cv.positive_float,
            }
        ),
        vol.Schema(
            {
                vol.Required(CONTROLLER_CONF["CONTROLLER_TYPE"]): vol.Equal(
                    XIAOMI_CONTROLLER
                ),
                vol.Required(CONTROLLER_CONF["REMOTE_ENTITY"]): cv.entity_id,
            }
        ),
        vol.Schema(
            {
                vol.Required(CONTROLLER_CONF["CONTROLLER_TYPE"]): vol.Equal(
                    MQTT_CONTROLLER
                ),
                vol.Required(CONTROLLER_CONF["MQTT_TOPIC"]): cv.string,
            }
        ),
        vol.Schema(
            {
                vol.Required(CONTROLLER_CONF["CONTROLLER_TYPE"]): vol.Equal(
                    UFOR11_CONTROLLER
                ),
                vol.Required(CONTROLLER_CONF["MQTT_TOPIC"]): cv.string,
            }
        ),
        vol.Schema(
            {
                vol.Required(CONTROLLER_CONF["CONTROLLER_TYPE"]): vol.Equal(
                    LOOKIN_CONTROLLER
                ),
                vol.Required(CONTROLLER_CONF["REMOTE_HOST"]): vol.All(
                    ipaddress.ip_address, cv.string
                ),
            }
        ),
        vol.Schema(
            {
                vol.Required(CONTROLLER_CONF["CONTROLLER_TYPE"]): vol.Equal(
                    ESPHOME_CONTROLLER
                ),
                vol.Required(CONTROLLER_CONF["ESPHOME_SERVICE"]): cv.string,
            }
        ),
        vol.Schema(
            {
                vol.Required(CONTROLLER_CONF["CONTROLLER_TYPE"]): vol.Equal(
                    ZHA_CONTROLLER
                ),
                vol.Required(CONTROLLER_CONF["ZHA_IEEE"]): cv.string,
                vol.Required(CONTROLLER_CONF["ZHA_ENDPOINT_ID"]): cv.positive_int,
                vol.Required(CONTROLLER_CONF["ZHA_CLUSTER_ID"]): cv.positive_int,
                vol.Required(CONTROLLER_CONF["ZHA_CLUSTER_TYPE"]): cv.string,
                vol.Required(CONTROLLER_CONF["ZHA_COMMAND"]): cv.positive_int,
                vol.Required(CONTROLLER_CONF["ZHA_COMMAND_TYPE"]): cv.string,
            }
        ),
    )

    return schema


class AbstractController(ABC):
    """Representation of a controller."""

    def __init__(self, hass, controller, encoding, controller_data, delay):
        """Initialize the controller."""
        self.hass = hass
        self._encoding = encoding
        self._controller_data = controller_data
        self._delay = delay
        # The toggle of RC5 and RC6 remotes for the next code that goes out.
        self.toggle = 0
        self._native_encoding = CONTROLLER_NATIVE_ENCODING[controller]

    def _conf(self, key):
        """Return a value from this controller's configuration."""
        return self._controller_data[CONTROLLER_CONF[key]]

    async def _call(self, domain: str, service: str, data: dict) -> None:
        """Call a service and wait for it, so that its errors come back."""
        await self.hass.services.async_call(domain, service, data, blocking=True)

    def _to_native(self, command):
        """Convert one stored command into this controller's native encoding."""
        return code_converter.convert(command, self._encoding, self._native_encoding)

    def _presses(self, command) -> list:
        """Return the codes of a command, each one as a new press of a key."""
        codes = []
        for single in command if isinstance(command, list) else [command]:
            codes.append(philips.alternate(single, self._encoding, self.toggle))
            self.toggle ^= 1
        return codes

    async def send(self, command):
        """Send a command, or each command of a list in order."""
        commands = self._presses(command)
        for index, single in enumerate(commands):
            if index:
                # Without a pause the device misses some of them.
                await asyncio.sleep(self._delay)
            await self._send_one(single)

    @abstractmethod
    async def _send_one(self, command):
        """Send a single stored command."""


class BroadlinkController(AbstractController):
    """Controls a Broadlink device."""

    async def send(self, command):
        """Send all the commands in one service call."""
        commands = self._presses(command)
        service_data = {
            ATTR_ENTITY_ID: self._conf("REMOTE_ENTITY"),
            "command": ["b64:" + self._to_native(single) for single in commands],
        }
        for key in ("DELAY_SECS", "NUM_REPEATS"):
            if CONTROLLER_CONF[key] in self._controller_data:
                service_data[CONTROLLER_CONF[key]] = self._conf(key)

        await self._call("remote", "send_command", service_data)

    async def _send_one(self, command):
        """Send a single stored command."""
        await self.send([command])


class XiaomiController(AbstractController):
    """Controls a Xiaomi device."""

    async def _send_one(self, command):
        """Send a single stored command."""
        encoding = code_converter.effective_encoding(command, self._encoding)
        # Xiaomi's own "Raw" is not a list of timings: it goes out untouched.
        if encoding != ENC_RAW or code_converter.is_timing_list(command):
            command = self._to_native(command)
            encoding = ENC_PRONTO

        await self._call(
            "remote",
            "send_command",
            {
                ATTR_ENTITY_ID: self._conf("REMOTE_ENTITY"),
                "command": encoding.lower() + ":" + command,
            },
        )


class MQTTController(AbstractController):
    """Controls a MQTT device."""

    async def _send_one(self, command):
        """Send a single stored command."""
        # On a generic topic the payload format belongs to whatever is on the
        # other end, so a file labelled with the native encoding is sent as is.
        if self._encoding != self._native_encoding:
            command = self._to_native(command)
        await self._publish(command)

    async def _publish(self, payload):
        """Publish a payload to the configured topic."""
        await self._call(
            "mqtt", "publish", {"topic": self._conf("MQTT_TOPIC"), "payload": payload}
        )


class LookinController(AbstractController):
    """Controls a LOOKin device."""

    async def _send_one(self, command):
        """Send a single stored command."""
        encoding = code_converter.effective_encoding(command, self._encoding)
        if encoding == ENC_RAW:
            path = "raw"
        else:
            command = self._to_native(command)
            path = "prontohex"
        if not LOOKIN_FORMATS[path].fullmatch(command):
            # It would go into the address as it is: nothing else may be there.
            raise ValueError("Not a code a LOOKin can take")
        host = self._conf("REMOTE_HOST")
        if ":" in host:
            host = f"[{host}]"  # an IPv6 address
        url = f"http://{host}/commands/ir/{path}/{quote(command, safe='')}"
        response = await self.hass.async_add_executor_job(
            functools.partial(requests.get, url, timeout=LOOKIN_TIMEOUT)
        )
        response.raise_for_status()


class ESPHomeController(AbstractController):
    """Controls a ESPHome device."""

    async def _send_one(self, command):
        """Send a single stored command."""
        # ESPHome expects a list of signed microseconds.
        command = self._to_native(command)
        if not command.strip().startswith("["):
            pulses = code_converter.decode_to_pulses(command, ENC_RAW)
            command = code_converter.encode_from_pulses(pulses, ENC_RAW)

        await self._call(
            "esphome", self._conf("ESPHOME_SERVICE"), {"command": json.loads(command)}
        )


class ZHAController(AbstractController):
    """Controls a ZHA device."""

    async def _send_one(self, command):
        """Send a single stored command."""
        # Tuya IR blasters under ZHA take a Tuya base64 code; files written for
        # them already hold one (labelled Raw) and pass through untouched.
        await self._call(
            "zha",
            "issue_zigbee_cluster_command",
            {
                "ieee": self._conf("ZHA_IEEE"),
                "endpoint_id": self._conf("ZHA_ENDPOINT_ID"),
                "cluster_id": self._conf("ZHA_CLUSTER_ID"),
                "cluster_type": self._conf("ZHA_CLUSTER_TYPE"),
                "command": self._conf("ZHA_COMMAND"),
                "command_type": self._conf("ZHA_COMMAND_TYPE"),
                "params": {"code": self._to_native(command)},
            },
        )


class UFOR11Controller(MQTTController):
    """Controls a UFO-R11 / ZS06 blaster through Zigbee2MQTT."""

    async def _send_one(self, command):
        """Send a single stored command."""
        # Not a generic topic: the payload is always a Tuya code.
        await self._publish(json.dumps({"ir_code_to_send": self._to_native(command)}))


MAX_TIMING = 0xFFFF  # microseconds
# The integrations whose emitters hold a pause of any length. The others get
# the limit of the Tuya blasters, which hold each timing in 16 bits.
LONG_PAUSE_PLATFORMS = ("broadlink", "esphome")


class TimingsCommand(InfraredCommand):
    """A stored code, as Home Assistant hands it to an infrared emitter."""

    def __init__(self, timings, modulation):
        """Initialize the command."""
        super().__init__(modulation=modulation)
        self._timings = timings

    def get_raw_timings(self):
        """Return the durations: marks are positive and spaces negative."""
        return self._timings


class InfraredController(AbstractController):
    """Sends through an infrared emitter entity of Home Assistant."""

    def _holds_long_pauses(self) -> bool:
        """Whether the emitter takes a pause longer than 65 ms as it is."""
        registry = er.async_get(self.hass)
        entity_id = er.async_resolve_entity_id(registry, self._conf("INFRARED_ENTITY"))
        emitter = registry.async_get(entity_id) if entity_id else None
        return emitter is not None and emitter.platform in LONG_PAUSE_PLATFORMS

    async def _send_one(self, command):
        """Send a single stored command."""
        pulses = code_converter.decode_to_pulses(command, self._encoding)
        if not self._holds_long_pauses():
            # Tuya blasters hold each timing in 16 bits, and Zigbee2MQTT rejects
            # the whole signal if one is longer, such as the pause many codes
            # end with.
            pulses = [min(p, MAX_TIMING) for p in pulses]
        timings = [p if i % 2 == 0 else -p for i, p in enumerate(pulses)]
        await async_send_command(
            self.hass,
            self._conf("INFRARED_ENTITY"),
            TimingsCommand(
                timings, code_converter.carrier_frequency(command, self._encoding)
            ),
        )
