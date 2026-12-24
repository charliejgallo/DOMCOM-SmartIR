# DOMCOM-SmartIR

Home Assistant integration that controls **climate**, **media player**, **fan** and **light** devices through infrared transmitters, using one library of device codes with *any* supported transmitter.

This is a fork of [litinoveweedle/SmartIR](https://github.com/litinoveweedle/SmartIR), itself a fork of the original [smartHomeHub/SmartIR](https://github.com/smartHomeHub/SmartIR). See [Credits](#credits).

Requires Home Assistant **2026.11** or newer.

## What this fork adds

- **Any code, any transmitter.** In the other versions a device file only works with the controller it was written for. Here the code is converted when it is sent: a file with Broadlink codes works on an ESPHome node or on a Tuya UFO-R11 / ZS06 blaster, with no manual conversion.
- **More devices.** The library joins the files of both previous projects: 508 device files (411 climate, 61 media player, 27 fan, 9 light).
- **Current Home Assistant.** Uses the `native_*` climate properties; the old ones stop working in 2027.11.
- **Fixes**, among them fans and media players, which are broken in the current code of the project this starts from. See the [changelog](CHANGELOG.md).
- **Tools** to identify a captured code, build a whole air conditioner file from a few captures, convert files, and bring new devices from the original project.

## Supported transmitters

| `controller_type` | Device | Sent as |
| ----------------- | ------ | ------- |
| `Broadlink` | [Broadlink](https://www.home-assistant.io/integrations/broadlink/) remotes | Base64 |
| `UFOR11` | Tuya ZS06 / Moes UFO-R11 through [Zigbee2MQTT](https://www.zigbee2mqtt.io/devices/UFO-R11.html) | Tuya |
| `ZHA` | Tuya IR blasters through [ZHA](https://www.home-assistant.io/integrations/zha/) (may need a quirk) | Tuya |
| `ESPHome` | [ESPHome](https://esphome.io/components/api.html) remote transmitter | Raw |
| `MQTT` | Any device that takes a raw list from a topic | Raw |
| `Xiaomi` | [Xiaomi IR Remote](https://www.home-assistant.io/integrations/remote.xiaomi_miio/) | Pronto |
| `LOOKin` | [LOOK.in Remote](http://look-in.club/devices/remote) | Pronto |

The transmitter is chosen only by `controller_type` in your configuration; the `supportedController` of the device file does not matter.

```yaml
climate:
  - platform: smartir
    name: Living room AC
    unique_id: living_room_ac
    device_code: 1832 # a file with Broadlink codes
    temperature_sensor: sensor.living_room_temperature
    controller_data:
      controller_type: UFOR11 # sent by a Tuya blaster
      mqtt_topic: zigbee2mqtt/living_room_blaster/set
```

### Limits of the conversion

- Only infrared. Radio (433/315 MHz) codes can only be sent by the Broadlink they were made for; anything else reports an error.
- Files with Xiaomi's own compressed `Raw` format only work with a Xiaomi.
- The repeat count stored in a few Broadlink codes is not carried over to other transmitters.
- Conversion to Xiaomi and LOOKin follows their documented format, but has not been tested on real devices.
- 510 codes of the library, 421 of them in `climate/1087`, are truncated or malformed in the projects they come from and cannot be converted.

## Installation

### HACS

Add `https://github.com/charliejgallo/DOMCOM-SmartIR` as a [custom repository](https://hacs.xyz/docs/faq/custom_repositories/) of type *Integration*, install it and restart Home Assistant.

If you have another SmartIR installed, remove it first: they share the `smartir` domain and cannot coexist. **Back up your `custom_codes` directory before that.**

### Manual

Download `smartir.zip` from the latest release and unpack it in `custom_components/smartir` of your configuration directory:

```
<config directory>/
|-- custom_components/
|   |-- smartir/
|       |-- __init__.py
|       |-- climate.py
        |-- controller.py
|       |-- fan.py
|       |-- media_player.py
        |--light.py
|       |-- codes/
|           |-- climate/
|               |-- 1000.json
|               |-- .....
|           |-- fan/
|               |-- 1000.json
|               |-- .....
|           |-- media_player/
|               |-- 1000.json
|               |-- .....
           |-- light/
|               |-- 1000.json
|               |-- .....
|       |-- custom_codes/
|           |-- climate/
|               |-- 1000.json
|               |-- .....
|           |-- fan/
|               |-- 1000.json
|               |-- .....
|           |-- media_player/
|               |-- 1000.json
|               |-- .....
          |-- light/
|               |-- 1000.json
|               |-- .....
```

## Device codes

The files in `codes` are replaced on every update. Put your own in `custom_codes/<climate|fan|media_player|light>/<number>.json`: that directory is kept, and it is read first, so it can also replace a file of the library. The format is described in [Codes syntax](docs/CODES_SYNTAX.md).

## Platform setup instructions

Click on the links below for instructions on how to configure each platform.

- [Climate platform](docs/CLIMATE.md)
- [Media Player platform](docs/MEDIA_PLAYER.md)
- [Fan platform](docs/FAN.md)
- [Light platform](docs/LIGHT.md)

## Debug logging ##
In case of any issues, especially if you are going to open the issue, enable debug logging first and reproduce your isse.
```
    custom_components.smartir.climate: debug
    custom_components.smartir.fan: debug
    custom_components.smartir.media_player: debug
    custom_components.smartir.light: debug
```

## Tools

All of them need only Python 3, and the web ones listen only on your own computer.

| Command | Use |
| ------- | --- |
| `python3 tools/ir_code_finder_web.py` | Paste a captured code and find the device files with the same signal, in whatever format they are stored |
| `python3 tools/ac_generator_web.py` | Build a complete air conditioner file from about a quarter of the captures |
| `python3 tools/convert_device.py IN.json OUT.json --to Tuya` | Convert a whole device file; not needed for normal use |
| `python3 tools/sync_upstream.py CHECKOUT [--apply]` | Bring new devices from the original SmartIR |

The generator learns how the remote encodes each setting and predicts the missing combinations. It was measured against 276 real air conditioners of the library: when its verification passed (147), it reproduced 97.3% of the combinations on average, 72% in the worst case. When verification fails, do not trust the file.

Devices imported from the original project are listed in [UPSTREAM_SYNC.md](docs/UPSTREAM_SYNC.md); a few have another number here because theirs was taken.

## Coming from another SmartIR

From litinoveweedle/SmartIR the configuration and the device files are the same.

From the original smartHomeHub/SmartIR:

1. Configuration *is* different! Do not use original configuration, refer to documentation for the proper syntax! Especially remove the `smartir:` section. I highly suggest to remove original SmartIR cnfiguration and create it from scratch based on configuration examples n the docs.
2. Codes *are* different! Please use codes maintained within this project. If you have custom codes, those will likely need some rework - check documentation for proper code files syntax. If your code file is not working enable debug logging and see the logs.
3. Code files placement *is* different! Please see following section before having nasty surprise!

## Development

```bash
python3 test_device_data.py codes/*/*.json   # validate the device files
python3 -m pytest tests                      # needs homeassistant and pytest
```

## Credits

- [smartHomeHub/SmartIR](https://github.com/smartHomeHub/SmartIR), by Vassilis Panos: the original project.
- [litinoveweedle/SmartIR](https://github.com/litinoveweedle/SmartIR), by Li Tin O've Weedle: the version this one starts from.
- Everybody who contributed device files to both projects.
- The Tuya code format was [documented by mildsunrise](https://gist.github.com/mildsunrise/1d576669b63a260d2cff35fda63ec0b5).

Distributed under the [MIT License](LICENSE), like both previous projects.
