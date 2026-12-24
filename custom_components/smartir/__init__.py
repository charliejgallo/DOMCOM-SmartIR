"""DOMCOM-SmartIR: devices controlled by infrared codes."""

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryError
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.event import async_track_entity_registry_updated_event

from .controller_const import CONTROLLER_CONF
from .entry import (
    CONF_DEVICE_TYPE,
    DOMAIN,
    ENTITY_CONTROLLER_KEYS,
    async_load_device,
    entity_area,
    entry_entities,
    to_entity_ids,
)
from .smartir_entity import CONF_CONTROLLER_DATA, CONF_DEVICE_CODE


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up a device added from the interface."""
    code = entry.options[CONF_DEVICE_CODE]
    device_data = await async_load_device(hass, entry.data[CONF_DEVICE_TYPE], code)
    if device_data is None:
        raise ConfigEntryError(
            translation_domain=DOMAIN,
            translation_key="invalid_code",
            translation_placeholders={"code": str(code)},
        )
    entry.runtime_data = device_data

    devices = dr.async_get(hass)
    is_new = not dr.async_entries_for_config_entry(devices, entry.entry_id)
    await hass.config_entries.async_forward_entry_setups(
        entry, [entry.data[CONF_DEVICE_TYPE]]
    )
    if is_new:
        _set_area(hass, entry)
    _drop_entity_area(hass, entry)

    @callback
    def renamed(event: Event) -> None:
        if "entity_id" in event.data.get("changes", {}):
            hass.config_entries.async_schedule_reload(entry.entry_id)

    if entities := entry_entities(hass, entry):
        entry.async_on_unload(
            async_track_entity_registry_updated_event(hass, entities, renamed)
        )
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a device."""
    return await hass.config_entries.async_unload_platforms(
        entry, [entry.data[CONF_DEVICE_TYPE]]
    )


@callback
def _set_area(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Put a new device in the area of its entity or of its transmitter.

    It is done once the entity exists, whose id would otherwise start with the
    name of the area, usually repeated in the name of the device.
    """
    controller = to_entity_ids(
        hass, entry.options[CONF_CONTROLLER_DATA], ENTITY_CONTROLLER_KEYS
    )
    emitter = controller.get(CONTROLLER_CONF["INFRARED_ENTITY"]) or controller.get(
        CONTROLLER_CONF["REMOTE_ENTITY"]
    )
    # An entity that comes from YAML may already have an area of its own.
    entities = er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
    area_id = next((entity.area_id for entity in entities if entity.area_id), None)
    if not (area_id := area_id or entity_area(hass, emitter)):
        return
    registry = dr.async_get(hass)
    for device in dr.async_entries_for_config_entry(registry, entry.entry_id):
        if not device.area_id:
            registry.async_update_device(device.id, area_id=area_id)


@callback
def _drop_entity_area(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Leave the area only in the device.

    An entity that comes from YAML keeps the area it had. Home Assistant asks
    to repair it when the entity goes by the name of its device.
    """
    entities = er.async_get(hass)
    devices = dr.async_get(hass)
    for entity in er.async_entries_for_config_entry(entities, entry.entry_id):
        device = devices.async_get(entity.device_id) if entity.device_id else None
        if (
            device
            and entity.area_id
            and entity.area_id == device.area_id
            and entity.name is None
        ):
            entities.async_update_entity(entity.entity_id, area_id=None)
