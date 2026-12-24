"""Controller names, encodings and configuration keys."""

from .code_converter import (
    ENC_BASE64,
    ENC_PRONTO,
    ENC_RAW,
    ENC_TUYA,
    ALL_ENCODINGS,
)

BROADLINK_CONTROLLER = "Broadlink"
XIAOMI_CONTROLLER = "Xiaomi"
MQTT_CONTROLLER = "MQTT"
LOOKIN_CONTROLLER = "LOOKin"
ESPHOME_CONTROLLER = "ESPHome"
ZHA_CONTROLLER = "ZHA"
UFOR11_CONTROLLER = "UFOR11"
# Any infrared emitter entity of Home Assistant; it takes the bare timings.
INFRARED_CONTROLLER = "Infrared"

# Native wire format each controller transmits in. The source code stored in a
# device file (its `commandsEncoding`) is converted to this before sending, so
# any source encoding may be used with any controller.
CONTROLLER_NATIVE_ENCODING = {
    BROADLINK_CONTROLLER: ENC_BASE64,
    XIAOMI_CONTROLLER: ENC_PRONTO,
    MQTT_CONTROLLER: ENC_RAW,
    LOOKIN_CONTROLLER: ENC_PRONTO,
    ESPHOME_CONTROLLER: ENC_RAW,
    ZHA_CONTROLLER: ENC_TUYA,
    UFOR11_CONTROLLER: ENC_TUYA,
    INFRARED_CONTROLLER: ENC_RAW,
}

# With universal conversion every controller accepts every known source
# encoding, so a device file is valid with any of them.
CONTROLLER_SUPPORT = {
    controller: ALL_ENCODINGS for controller in CONTROLLER_NATIVE_ENCODING
}

CONTROLLER_CONF = {
    "CONTROLLER_TYPE": "controller_type",
    "INFRARED_ENTITY": "infrared_entity",
    "REMOTE_ENTITY": "remote_entity",
    "NUM_REPEATS": "num_repeats",
    "DELAY_SECS": "delay_secs",
    "MQTT_TOPIC": "mqtt_topic",
    "REMOTE_HOST": "remote_host",
    "ESPHOME_SERVICE": "esphome_service",
    "ZHA_IEEE": "zha_ieee",
    "ZHA_ENDPOINT_ID": "zha_endpoint_id",
    "ZHA_CLUSTER_ID": "zha_cluster_id",
    "ZHA_CLUSTER_TYPE": "zha_cluster_type",
    "ZHA_COMMAND": "zha_command",
    "ZHA_COMMAND_TYPE": "zha_command_type",
}
