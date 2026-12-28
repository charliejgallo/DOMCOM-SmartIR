"""Moving the devices set up in YAML to the interface."""

from homeassistant.config_entries import SOURCE_IMPORT
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.issue_registry import IssueSeverity, async_create_issue

from . import code_converter
from .controller_const import CONTROLLER_CONF, INFRARED_CONTROLLER, UFOR11_CONTROLLER
from .entry import CONF_DEVICE_TYPE, DOMAIN
from .smartir_entity import CONF_UNIQUE_ID

DOCUMENTATION = "https://github.com/charliejgallo/DOMCOM-SmartIR#moving-from-yaml"


async def async_import_yaml(hass: HomeAssistant, device_type: str, config) -> bool:
    """Move a device to the interface; False when it has to stay in YAML.

    It runs on every start while the device is still in YAML. Once moved, the
    settings of the interface are the ones that count.
    """
    if not config.get(CONF_UNIQUE_ID):
        # Without it there is no way to recognise the device the next time.
        _report(hass, "yaml_without_id", config[CONF_NAME])
        return False

    # Two devices with one identifier: the second one cannot be told apart.
    seen = hass.data.setdefault(DOMAIN, {}).setdefault("yaml_ids", {})
    name = config[CONF_NAME]
    if seen.setdefault((device_type, config[CONF_UNIQUE_ID]), name) != name:
        _report(hass, "yaml_repeated_id", name)
        return True

    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_IMPORT},
        data={**config, CONF_DEVICE_TYPE: device_type},
    )
    if (
        result["type"] is not FlowResultType.CREATE_ENTRY
        and result.get("reason") != "already_configured"
    ):
        return False
    _report(hass, "yaml_imported", config[CONF_NAME])
    return True


@callback
def _report(hass: HomeAssistant, issue: str, name: str) -> None:
    """List the device in the repair notice of its kind."""
    names = hass.data.setdefault(DOMAIN, {}).setdefault(issue, set())
    names.add(name)
    async_create_issue(
        hass,
        DOMAIN,
        issue,
        is_fixable=False,
        severity=IssueSeverity.WARNING,
        learn_more_url=DOCUMENTATION,
        translation_key=issue,
        translation_placeholders={
            "devices": "\n".join(f"- {found}" for found in sorted(names))
        },
    )


def _all_can_be_sent(commands, encoding: str) -> bool:
    """Whether every code of a device file can become infrared timings."""
    if isinstance(commands, dict):
        commands = list(commands.values())
    if isinstance(commands, list):
        return all(_all_can_be_sent(command, encoding) for command in commands)
    if not commands:
        return True
    try:
        return bool(code_converter.decode_to_pulses(commands, encoding))
    except Exception:  # noqa: BLE001 - whatever the reason, it cannot be sent
        return False


async def async_find_emitter(
    hass: HomeAssistant, controller: dict, device_data: dict
) -> dict:
    """Replace a Zigbee2MQTT topic by the emitter of the same blaster.

    Only when there is no doubt, that is, when a single emitter belongs to a
    blaster with the name written in the topic. Otherwise the controller is returned untouched.
    """
    if controller[CONTROLLER_CONF["CONTROLLER_TYPE"]] != UFOR11_CONTROLLER:
        return controller
    topic = controller[CONTROLLER_CONF["MQTT_TOPIC"]]
    devices = dr.async_get(hass)
    emitters = [
        entity.id
        for entity in er.async_get(hass).entities.values()
        if entity.domain == "infrared"
        and entity.original_device_class == "emitter"
        and not entity.disabled_by
        and entity.device_id
        and (device := devices.async_get(entity.device_id))
        and device.name
        and topic.endswith(f"/{device.name}/set")
        and any(identifier[0] == "mqtt" for identifier in device.identifiers)
    ]
    if len(emitters) != 1:
        return controller
    if not await hass.async_add_executor_job(
        _all_can_be_sent, device_data["commands"], device_data["commandsEncoding"]
    ):
        return controller
    return {
        CONTROLLER_CONF["CONTROLLER_TYPE"]: INFRARED_CONTROLLER,
        CONTROLLER_CONF["INFRARED_ENTITY"]: emitters[0],
    }
