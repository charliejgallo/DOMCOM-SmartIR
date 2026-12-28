# SmartIR Devices Codes Files syntax

## Questions and corrections

- Questions, and codes that are wrong or missing, are welcome as [issues](https://github.com/charliejgallo/DOMCOM-SmartIR/issues).
- A pull request with a device file, or with a correction to this page, is welcome too. See [CONTRIBUTING.md](../CONTRIBUTING.md).

## Device codes JSON file

If you decide to modify or create your own device file you need to do it in the `config/custom_components/smartir/custom_codes/<type>/` directory, where `<type>` is `climate`, `fan`, `media_player` or `light`. Any changes inside `codes` directory will be lost when the integration is updated!

- If you need to modify existing file from the `codes` directory please copy it into `custom_codes` first.
- If you need to create new device file please choose free four digit file name (not used by existing json file in the `codes/your_class` directory) and create json file with given name in the `custom_codes/your_class`

Each different class (Climate, Fan, Media Player, Light) device file has common part and then class specific part. Please take look to some existing files as examples. It is very easy to make error in JSON file structure when editing. Use any available JSON format checker to validate it after editing - for example [JSON Lint](https://jsonlint.com/)

## Common declaration part

```yaml:
{
    "manufacturer": "Toyotomi",
    "supportedModels": [
        "AKIRA GAN/GAG-A128 VL"
    ],
    "supportedController": "Broadlink",
    "commandsEncoding": "Base64",
```

| json attribute        | mandatory |        type        | description                                                                                                                                                                                                                                                                                               |
| --------------------- | :-------: | :----------------: | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `manufacturer`        |   `yes`   |      `string`      | Manufacturer name of the device you intend to control                                                                                                                                                                                                                                                     |
| `supportedModels`     |   `yes`   | `array of strings` | List of devices names supported by this file                                                                                                                                                                                                                                                              |
| `supportedController` |   `yes`   |      `string`      | The transmitter the codes were made for. One of `Broadlink`, `Xiaomi`, `MQTT`, `LOOKin`, `ESPHome`, `ZHA`, `UFOR11`, `Infrared`. Since 2.0 it is only informational: any file works with any transmitter, with the exceptions listed in [Limits of the conversion](../README.md#limits-of-the-conversion) |
| `commandsEncoding`    |   `yes`   |      `string`      | Format the codes are stored in. One of `Base64`, `Hex`, `Pronto`, `Raw`, `Tuya`; DOMCOM-SmartIR converts it to what the configured controller needs                                                                                                                                                       |

## Climate specific

### Climate declaration part

```yaml:
    "temperatureUnit": "C",
    "minTemperature": 16,
    "maxTemperature": 30,
    "precision": 1,
    "operationModes": [
        "auto",
        "heat",
        "cool",
        "heat_cool",
        "fan_only",
        "dry"
    ],
    "presetModes": [
        "none",
        "eco",
        "hi_power"
    ],
    "fanModes": [
        "low",
        "mid",
        "high",
        "auto"
    ],
    "swingModes": [
        "off",
        "swing",
        "high",
        "auto"
    ],
```

| json attribute    | mandatory |        type        | description                                                                                                                                                                                                                                                                                                                |
| ----------------- | :-------: | :----------------: | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `temperatureUnit` |   `yes`   |      `string`      | Temperature unit used by you device (this can be different to the HA default temperature unit). Can be one of the `C`, `F`, `K`                                                                                                                                                                                            |
| `minTemperature`  |   `yes`   |    `int, float`    | Minimum device supported temperature. Can be float or integer depending on the `precision`                                                                                                                                                                                                                                 |
| `maxTemperature`  |   `yes`   |    `int, float`    | Maximum device supported temperature. Can be float or integer depending on the `precision`                                                                                                                                                                                                                                 |
| `precision`       |   `yes`   |    `int, float`    | This is size of the temperature steps you can set in the target temperature (if you set you temperature in 1 degree steps it will be `1`, if in half degrees it will be `0.5`, etc). Supported precisions are `2`, `1`, `0.5`, `0.1`                                                                                       |
| `operationModes`  |   `yes`   | `array of strings` | List of the modes your device can operate in. This has to be subset of the HA climate [HVAC modes](https://developers.home-assistant.io/docs/core/entity/climate#hvac-modes). No customs modes are possible! Do not list `off` mode here it is included by default.                                                        |
| `presetModes`     |   `no`    | `array of strings` | List of the preset modes your device can operate in. Does you device support different ways to operate under any given operationMode? For example can your AC units can do `eco` and `hi-power` cooling? Than those shall be listed here. The preset modes names could be freely defined to match naming used by your device. |
| `fanModes`        |   `no`    | `array of strings` | List of the fan modes your device can operate in. Does you device support fan modes? High, low, auto, etc.? Than those shall be listed here. The fan modes names could be freely defined to match naming used by your device.                                                                                              |
| `swingModes`      |   `no`    | `array of strings` | List of the fan swing modes your device can operate in. Does you device support different ways how your fan grills move? Than those shall be listed here. The swing modes names could be freely defined to match naming used by your device.                                                                               |

### Climate commands

Now when all modes supported by your device (operation, presets, fan, swing) are declared, you need to records IR command for their combination for any target temperature. There may be some tools to help you to help with such process.

#### Climate `off` commands

Most of the controlled devices have single `off` command, which is used to switch device off. In some more rare cases, there is different command for each operational mode device is currently working in. So for `cool` operational mode there could be `off_cool` command, for `heat` operational mode `off_heat`, etc. You need to have either `off` command or `off_MODE` command for all you operational codes declared.

```yaml:
    "commands": {
        "off": "JgCSAAABKHQKDGgDTFS.............",
```

or

```yaml:
    "commands": {
        "off_cool": "JgCSAAABKHQKDGgDEht.............",
        "off_heat": "JgCSAAABKHQKDGgDFth.............",
        "off_dry": "JgCSAAABKHQKDGgDFht.............",
        ...
```

#### Climate `on` commands

In some cases, controlled device have dedicated `on` command (Otherwise device is switched on by the operation command and dedicated IR code to switch it on is not required). In case your `on` and `off` command are same, SmartIR not send `on` or `off` command again, if the device is assumed to be already in desired state. As without power sensor devices state is only assumed it is highly suggested to use in this case power sensor feature.

```yaml:
    "commands": {
        "on": "JgCSAAABKHQKDGgHtSq.............",
```

#### Climate operation commands

These are command to set controlled device into desired work state. Due to the nature how HVAC units works, all the modes and temperature are contained in single IR command. Therefore you need to records and declare IR commands for the all combinations of the modes and temperatures. The complete structure would look like:

`operation mode` -> `preset mode` -> `fan mode` -> `swing mode` -> `temperature` -> `recorded IR command`

```yaml:
    "commands": {
        "cool": {
            "eco": {
                "low": {
                    "swing": {
                        "16": "JgCSAAABKZIXEBcRFz.............",
                        "17": "JgCSAAABKHQKDGgDHz.............",
                        ...
                    },
```

- If your device doesn't support some of the modes types at all (and you did not declare them in the declaration part - for example presetModes are not supported) then simply skip given level (`operation mode` -> `fan mode` -> `swing mode` -> `temperature` -> `recorded IR command`). Only `operation mode` level is required, all lower levels are optional.

```yaml:
    "commands": {
        "cool": {
            "low": {
                "swing": {
                    "16": "JgCSAAABKZIXEBcRFz.............",
                    "17": "JgCSAAABKHQKDGgDHz.............",
                    ...
                },
```

- If you device doesn't support some mode under given higher level mode (for example temperatures are not supported under fan_only operation mode, or presetModes are not supported under dry operation mode), you have three possibilities how to address this:

  1. Use `-` as 'catch all' mode name/temperature. Using this approach has additional behavior - if you change mode/temperature which to the value covered by `-` the value will not change in the HA. Example: temperatures are not supported under fan_only operation mode - when you will try to change temperature using `-` key the temperature in HA stays same:

  ```yaml:
  "commands": {
      "fan_only": {
          "-": {
              "low": {
                  "swing": {
                      "-": "JgCSAAABKZIXEBcRFz............."
                  },
  ```

  2. Define some default mode (i.e. something like `none` or `default` but any name will do) as first in the declaration section and use it as default failover mode. Example: if you are running for example in the operation mode `cool` with preset mode `eco` and you change operation mode to `dry` which doesn't support presets, then it will try to select first available preset in the order presets are declared in the `presetModes` - and it will therefore choose your first one - `none`:

  ```yaml:
  "commands": {
      "cool": {
          "eco": {
              "low": {
                  "swing": {
                      "16": "JgCSAAABKZIXEBcRFz............."
                  },
          ...
      "dry": {
          "none": {
              "low": {
                  "swing": {
                      "16": "JgCSAAABKZIXEBcRFz............."
                  },
  ```

  3. Duplicate same IR command to all keys. This approach is not suggested and multiple occurrence of the same IR command will be logged by the validator to the HA log. Example: temperature setting is not supported in the fan_only mode and all commands are same:

  ```yaml:
  "commands": {
      "fan_only": {
          "normal": {
              "low": {
                  "swing": {
                      "16": "JgCSAAABKZIXEBcRFz.............",
                      "17": "JgCSAAABKZIXEBcRFz.............",
                      "18": "JgCSAAABKZIXEBcRFz.............",
                      ...
                  },
  ```

## Light specific

### Light declaration part

```yaml:
    "brightness": [26, 51, 77, 102, 128, 153, 179, 204, 230, 255],
    "colorTemperature": [
      2700, 4600, 6500
    ],
```

| json attribute     | mandatory |      type      | description                                                                                                                                                                           |
| ------------------ | :-------: | :------------: | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `brightness`       |   `no`    | `array of int` | List of supported brightness levels for the light in the range of 1 to 255, from the lowest to the highest.                                                                           |
| `colorTemperature` |   `no`    | `array of int` | List of supported color temperatures for the light in Kelvin (K), from the warmest to the coldest. Only a light with `warmer` and `colder`, or `colorTemperature`, commands needs it. |

### Light commands

#### Light `off` commands

The off command specifies the IR code used to turn off the light. This command is necessary for any basic light control setup.

```yaml:
    "commands": {
        "off": "JgCSAAABKHQKDGgHtSq.............",
```

#### Light `on` commands

The on command is used to power on the device. In some cases, a dedicated on command is not required if the device can be turned on by setting a brightness or color temperature value.
Since the device state is only assumed without a power sensor, it is highly recommended to use the power sensor feature in this case.

```yaml:
    "commands": {
        "on": "JgCSAAABKHQKDGgHtSq.............",
```

#### Light `night` commands

If a night command is specified, there is a special case when the requested brightness is 1, using the defined command:

```yaml:
"commands": {
    "night": "JgCSAAABKZIXEBcRFz.............",
```

#### Light brightness control

The brightness control functionality enables dynamic adjustments to the light’s intensity. This can be achieved through general brighten and dim commands or by specifying individual commands for each supported brightness level.

##### Light brighten and dim commands

The brighten and dim commands incrementally adjust the brightness up or down, respectively.

```yaml:
"commands": {
    "brighten": "JgCSAAABKZIXEBcRFz.............",
    "dim": "JgCSAAABKZIXEBcRFz.............",
```

##### Light brightness commands

Alternatively, each supported brightness level can have a dedicated command.

```yaml:
"commands": {
    "brightness": {
      "26": "JgCSAAABKZIXEBcRFz.............",
      "51": "JgCSAAABKZIXEBcRFz.............",
      ...
    }
```

#### Light color temperature control

Color temperature control allows users to adjust the warmth or coolness of the light. Similar to brightness, this can be managed with general commands or specific values.

##### Light colder and warmer commands

The colder and warmer commands provide a general way to adjust the color temperature incrementally.

```yaml:
"commands": {
    "colder": "JgCSAAABKZIXEBcRFz.............",
    "warmer": "JgCSAAABKZIXEBcRFz.............",
```

##### Light colorTemperature commands

Alternatively, commands can be defined for each supported color temperature value.

```yaml:
"commands": {
    "colorTemperature": {
      "2700": "JgCSAAABKZIXEBcRFz.............",
      "4600": "JgCSAAABKZIXEBcRFz.............",
      "6500": "JgCSAAABKZIXEBcRFz............."
    }
```

## Fan specific

### Fan declaration part

```json
    "speed": ["low", "medium", "high"],
```

| json attribute | mandatory |        type        | description                                                                                                                                                              |
| -------------- | :-------: | :----------------: | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `speed`        |   `yes`   | `array of strings` | Names of the speeds, from the slowest to the fastest. The names are free. Home Assistant shows the speed as a percentage, taken from the place of the name in this list. |

### Fan commands

A fan that turns one way has its speeds under `default`, with one code for each name of `speed`:

```json
    "commands": {
        "off": "JgB6ACgPKRAMKSkQKA8p.............",
        "default": {
            "low": "JgCSACkPKRAMKSsOKA8M.............",
            "medium": "JgCSACgPKQ8LLCgPKRAM.............",
            "high": "JgCSACgPKRALKSsOKQ4M............."
        }
    }
```

A fan that turns both ways has `forward` and `reverse` instead of `default`, each with one code for each speed. Home Assistant only shows the direction when the file has both:

```json
    "commands": {
        "off": "JgCSAAABKHQKDGgHtSq.............",
        "oscillate": "JgCSAAABKHQKDGgDTFS.............",
        "forward": {
            "low": "JgCSAAABKZIXEBcRFz.............",
            "medium": "JgCSAAABKHQKDGgDHz.............",
            "high": "JgCSAAABKHQKDGgDEht............."
        },
        "reverse": {
            "low": "JgCSAAABKHQKDGgDFth.............",
            "medium": "JgCSAAABKHQKDGgDFht.............",
            "high": "JgCSAAABKHQKDGgDHtS............."
        }
    }
```

- `off` turns the fan off. Without it Home Assistant cannot turn the fan off.
- `on` is optional, for a fan that needs its power key before a speed: it is sent first, and the code of the speed after it. Leave it out when the code of a speed already turns the fan on. When one key turns the fan on and off, put its code in both `on` and `off`: it is not sent again when the fan is already in that state.
- `oscillate` is optional: the code of the key for oscillation. With it, the fan has the oscillation switch in Home Assistant. It is sent when the switch is turned on; while the fan oscillates, a change of speed sends the code of the speed.
- Any other key of `commands` is not used.

[`codes/fan/1040.json`](../codes/fan/1040.json) is a short file of the first kind, and [`codes/fan/3200.json`](../codes/fan/3200.json) one of the second.

## Media Player specific

A media player has no declaration part of its own, only commands. Leave out the ones that the device does not have:

```json
    "commands": {
        "on": "JgBQAAAB...",
        "off": "JgBQAAAB...",
        "volumeUp": "JgBQAAAB...",
        "volumeDown": "JgBQAAAB...",
        "mute": "JgBQAAAB...",
        "nextChannel": "JgBQAAAB...",
        "previousChannel": "JgBQAAAB...",
        "sources": {
            "HDMI 1": "JgBQAAAB...",
            "HDMI 2": ["JgBQAAAB...", "JgBQAAAB..."],
            "Channel 0": "JgBQAAAB...",
            "Channel 1": "JgBQAAAB..."
        }
    }
```

- When one button turns the device on and off, put its code in both `on` and `off`.
- `sources` holds the inputs and any other button. Each one appears in the source list of Home Assistant.
- `Channel 0` to `Channel 9` are the digits, needed to [change channels](MEDIA_PLAYER.md#changing-channels).
- A command can be a list of codes. They are sent in order, with the *Delay between signals* of the device (`delay` in YAML) between them.
- In a device without channels, `nextChannel` and `previousChannel` can hold the buttons that change the track.

A Flipper Zero remote can be [converted into this format](../README.md#flipper-zero-remotes).
