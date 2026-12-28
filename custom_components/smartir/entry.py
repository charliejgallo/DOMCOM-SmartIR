"""Devices added from the interface: from a config entry to an entity."""

from homeassistant.components.climate.const import HVAC_MODES, HVACMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import (
    area_registry as ar,
    device_registry as dr,
    entity_registry as er,
)
from homeassistant.helpers.device_registry import DeviceInfo

from . import library
from .controller_const import CONTROLLER_CONF
from .smartir_entity import (
    CONF_CONTROLLER_DATA,
    CONF_DELAY,
    CONF_DEVICE_CODE,
    CONF_DEVICE_INFO,
    CONF_POWER_SENSOR,
    CONF_POWER_SENSOR_DELAY,
    CONF_POWER_SENSOR_RESTORE_STATE,
    CONF_UNIQUE_ID,
    DEFAULT_DELAY,
    DEFAULT_POWER_SENSOR_DELAY,
    load_device_data_file,
)

DOMAIN = "smartir"
CONF_DEVICE_TYPE = "device_type"
CONF_TEMPERATURE_SENSOR = "temperature_sensor"
CONF_HUMIDITY_SENSOR = "humidity_sensor"

# Settings that hold an entity.
ENTITY_SETTINGS = (CONF_TEMPERATURE_SENSOR, CONF_HUMIDITY_SENSOR, CONF_POWER_SENSOR)
ENTITY_CONTROLLER_KEYS = (
    CONTROLLER_CONF["INFRARED_ENTITY"],
    CONTROLLER_CONF["REMOTE_ENTITY"],
)


async def async_load_device(hass: HomeAssistant, device_type: str, code) -> dict | None:
    """Return the device data of a code, or None when missing or invalid."""
    check_data = {"hvac_modes": [mode for mode in HVAC_MODES if mode != HVACMode.OFF]}
    return await load_device_data_file(
        {CONF_DEVICE_CODE: code}, device_type, check_data, hass
    )


def to_stored(hass: HomeAssistant, values: dict, keys) -> dict:
    """Replace entity ids by registry ids, which survive a rename."""
    registry = er.async_get(hass)
    return {
        key: found.id if key in keys and (found := registry.async_get(value)) else value
        for key, value in values.items()
    }


def to_entity_ids(hass: HomeAssistant, values: dict, keys) -> dict:
    """Replace registry ids by entity ids, leaving out deleted entities."""
    registry = er.async_get(hass)
    result = {}
    for key, value in values.items():
        if key in keys:
            value = er.async_resolve_entity_id(registry, value)
            if value is None:
                continue
        result[key] = value
    return result


def entry_entities(hass: HomeAssistant, entry: ConfigEntry) -> set[str]:
    """Return the entity ids a device depends on."""
    controller = entry.options[CONF_CONTROLLER_DATA]
    return {
        value
        for values, keys in (
            (entry.options, ENTITY_SETTINGS),
            (controller, ENTITY_CONTROLLER_KEYS),
        )
        for key, value in to_entity_ids(hass, values, keys).items()
        if key in keys
    }


def entry_config(hass: HomeAssistant, entry: ConfigEntry) -> dict:
    """Return the settings of an entry the way the entities expect them."""
    data = entry.runtime_data
    return {
        CONF_DELAY: DEFAULT_DELAY,
        CONF_POWER_SENSOR_DELAY: DEFAULT_POWER_SENSOR_DELAY,
        CONF_POWER_SENSOR_RESTORE_STATE: True,
        **to_entity_ids(hass, entry.options, ENTITY_SETTINGS),
        CONF_CONTROLLER_DATA: to_entity_ids(
            hass, entry.options[CONF_CONTROLLER_DATA], ENTITY_CONTROLLER_KEYS[1:]
        ),
        # The devices that come from YAML keep the identifier they had there.
        CONF_UNIQUE_ID: entry.data.get(CONF_UNIQUE_ID, entry.entry_id),
        CONF_DEVICE_INFO: DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer=library.brand(data["manufacturer"]),
            model=", ".join(str(model) for model in data["supportedModels"][:3]),
            model_id=str(entry.options[CONF_DEVICE_CODE]),
        ),
    }


def entity_area(hass: HomeAssistant, entity_id: str | None) -> str | None:
    """Return the area of an entity, its own or the one of its device."""
    if not entity_id or not (entity := er.async_get(hass).async_get(entity_id)):
        return None
    if entity.area_id:
        return entity.area_id
    device = (
        dr.async_get(hass).async_get(entity.device_id) if entity.device_id else None
    )
    return device.area_id if device else None


def suggest_sensors(hass: HomeAssistant, emitter: str | None) -> dict[str, str]:
    """Propose the temperature and humidity sensors that go with an emitter.

    In order: the ones of the emitter's own device, the ones set as the
    reference of its area, the only device of the area that measures both, and
    the only sensor of its kind there. When in doubt it proposes nothing.
    """
    registry = er.async_get(hass)
    entity = registry.async_get(emitter) if emitter else None
    if entity is None:
        return {}
    area_id = entity_area(hass, emitter)
    area = ar.async_get(hass).async_get_area(area_id) if area_id else None

    kinds = {CONF_TEMPERATURE_SENSOR: "temperature", CONF_HUMIDITY_SENSOR: "humidity"}
    nearby = {setting: [] for setting in kinds}
    own = {setting: [] for setting in kinds}
    for sensor in registry.entities.values():
        if (
            sensor.domain != "sensor"
            or sensor.entity_category
            or sensor.disabled_by
            or sensor.hidden_by
        ):
            continue
        device_class = sensor.device_class or sensor.original_device_class
        for setting, kind in kinds.items():
            if device_class != kind:
                continue
            if entity.device_id and sensor.device_id == entity.device_id:
                own[setting].append(sensor)
            elif area_id and entity_area(hass, sensor.entity_id) == area_id:
                nearby[setting].append(sensor)

    # Devices of the area with exactly one sensor of each kind.
    counts = [
        [sensor.device_id for sensor in sensors if sensor.device_id]
        for sensors in nearby.values()
    ]
    both = {
        device
        for device in counts[0]
        if all(devices.count(device) == 1 for devices in counts)
    }

    result = {}
    for setting, kind in kinds.items():
        reference = getattr(area, f"{kind}_entity_id", None)
        paired = [s for s in nearby[setting] if len(both) == 1 and s.device_id in both]
        if len(own[setting]) == 1:
            result[setting] = own[setting][0].entity_id
        elif reference:
            result[setting] = reference
        elif len(paired) == 1:
            result[setting] = paired[0].entity_id
        elif len(nearby[setting]) == 1:
            result[setting] = nearby[setting][0].entity_id
    return result
