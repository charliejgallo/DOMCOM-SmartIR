<!-- ha-marketplace:exclude-start -->
<p align="center">
  <a href="https://domcom.ar"><img src="docs/brand/banner-smartir.svg" width="100%" alt="DOMCOM SmartIR: any IR code, any transmitter"></a>
</p>

<p align="center">
  <a href="https://github.com/charliejgallo/DOMCOM-SmartIR/releases/latest"><img src="https://img.shields.io/github/v/release/charliejgallo/DOMCOM-SmartIR?style=flat-square&color=385492" alt="Latest release"></a>
  <a href="https://domcom.ar"><img src="https://img.shields.io/badge/web-domcom.ar-385492?style=flat-square" alt="domcom.ar"></a>
</p>

<p align="center">
  <a href="#what-this-fork-adds">What this fork adds</a> ·
  <a href="#adding-a-device">Adding a device</a> ·
  <a href="#supported-transmitters">Supported transmitters</a> ·
  <a href="#credits">Credits</a>
</p>
<!-- ha-marketplace:exclude-end -->

# DOMCOM-SmartIR

Home Assistant integration that controls **climate**, **media player**, **fan** and **light** devices through infrared transmitters, using one library of device codes with *any* supported transmitter.

This is a fork of [litinoveweedle/SmartIR](https://github.com/litinoveweedle/SmartIR), itself a fork of the original [smartHomeHub/SmartIR](https://github.com/smartHomeHub/SmartIR). See [Credits](#credits).

Requires Home Assistant **2026.11** or newer.

<!-- ha-marketplace:exclude-start -->
[![Open your Home Assistant and show this repository in the Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=charliejgallo&repository=DOMCOM-SmartIR&category=integration)
<!-- ha-marketplace:exclude-end -->

## What this fork adds

- **Set up from the interface.** Devices are added, changed and removed in *Settings > Devices & services*, without YAML or restarts. You can try a code before saving it.
- **Recognises your remote.** With an infrared receiver, press a key and it shows the codes that match.
- **Any code, any transmitter.** In the other versions a device file only works with the controller it was written for. Here the code is converted when it is sent: a file with Broadlink codes works on an ESPHome node or on a Tuya UFO-R11 / ZS06 blaster, with no manual conversion.
- **More devices.** The library joins the files of both previous projects: 508 device files (411 climate, 61 media player, 27 fan, 9 light).
- **Current Home Assistant.** Uses the `native_*` climate properties; the old ones stop working in 2027.11.
- **Fixes**, among them fans and media players, which are broken in the current code of the project this starts from. See the [changelog](CHANGELOG.md).
- **Tools** to identify a captured code, build a whole air conditioner file from a few captures, convert files, and bring new devices from the original project.

## Adding a device

1. Go to *Settings > Devices & services > Add integration* and choose **DOMCOM-SmartIR**.
2. Choose what you want to control: an air conditioner, a TV or audio device, a fan or a light.
3. Choose the infrared emitter that points at it. The list has every emitter Home Assistant knows; if yours is missing, mark *My transmitter is not in the list* and fill in its settings.
4. Find the code: [with your remote](#recognising-the-remote), by manufacturer and model, or by its number.
5. Try it with **Turn on** and **Turn off**. If the equipment does not respond, **Go to the next code**. When it does, **Use this code**.
6. Give it a name. For an air conditioner, the temperature and humidity sensors of the room are suggested, and you can choose others.

<p>
  <img src="docs/images/interface-recognised.png" width="410" alt="Recognised codes: what the captured signal means in each one">
  <img src="docs/images/interface-try.png" width="410" alt="Trying a code: turn on, turn off, use it or go to the next one">
</p>

To change something later, use the gear of the device: its sensors and settings, its code or its emitter.

### Recognising the remote

This option appears when Home Assistant has an infrared receiver, such as a Tuya blaster in Zigbee2MQTT. If the emitter you chose has one, that is the one it uses.

1. Set the remote to a state you can recognise, for example *cool* at 24°.
2. Choose **Recognise my remote**, bring the remote close to the receiver and press a key once, within 30 seconds.
3. The list shows what your signal means in each code. Choose one that says the same as the screen of your remote.

Many brands share a protocol, so there may be several codes. Capture another signal with a different mode or temperature to narrow them down, and then try them. Some remotes, mostly of TVs and fans, use a kind of signal that cannot be recognised; look for those by manufacturer.

### Modes and temperatures

A code may offer more than your equipment has, such as heating in a unit that only cools. In *Advanced settings* you can remove modes and change the lowest and highest temperature Home Assistant shows.

<img src="docs/images/interface-advanced.png" width="410" alt="Advanced settings with the heat mode removed">

## Moving from YAML

Devices set up in YAML move to the interface on their own the first time you start this version. They keep their name, entity, area, history and settings.

- A notice in *Settings > Repairs* lists the ones that moved. What YAML says about them is no longer used, so you can remove their `platform: smartir` blocks and restart.
- A device needs a `unique_id` to move. Without one it keeps working from YAML, and another notice tells you.
- A Tuya blaster set up with `UFOR11` starts using its infrared emitter in Home Assistant, when there is no doubt about which one it is.

You can still write devices in YAML; the variables are described for [climate](docs/CLIMATE.md), [media player](docs/MEDIA_PLAYER.md), [fan](docs/FAN.md) and [light](docs/LIGHT.md). Those with a `unique_id` move as well.

## Supported transmitters

| `controller_type` | Device | Sent as |
| ----------------- | ------ | ------- |
| `Infrared` | Any [infrared emitter](https://www.home-assistant.io/integrations/infrared/) entity of Home Assistant | Raw |
| `Broadlink` | [Broadlink](https://www.home-assistant.io/integrations/broadlink/) remotes | Base64 |
| `UFOR11` | Tuya ZS06 / Moes UFO-R11 through [Zigbee2MQTT](https://www.zigbee2mqtt.io/devices/UFO-R11.html) | Tuya |
| `ZHA` | Tuya IR blasters through [ZHA](https://www.home-assistant.io/integrations/zha/) (may need a quirk) | Tuya |
| `ESPHome` | [ESPHome](https://esphome.io/components/api.html) remote transmitter | Raw |
| `MQTT` | Any device that takes a raw list from a topic | Raw |
| `Xiaomi` | [Xiaomi IR Remote](https://www.home-assistant.io/integrations/remote.xiaomi_miio/) | Pronto |
| `LOOKin` | [LOOK.in Remote](http://look-in.club/devices/remote) | Pronto |

The `supportedController` of the device file does not matter: the transmitter is the one you choose. In the interface, the emitters of the first row are the ones listed, and the others are set up by hand. In YAML it is the `controller_type`:

```yaml
climate:
  - platform: smartir
    name: Living room AC
    unique_id: living_room_ac
    device_code: 1832 # a file with Broadlink codes
    temperature_sensor: sensor.living_room_temperature
    controller_data:
      controller_type: Infrared # sent by any emitter
      infrared_entity: infrared.living_room_blaster
```

### Limits of the conversion

- Only infrared. Radio (433/315 MHz) codes can only be sent by the Broadlink they were made for; anything else reports an error.
- Files with Xiaomi's own compressed `Raw` format only work with a Xiaomi.
- The repeat count stored in a few Broadlink codes is not carried over to other transmitters.
- Conversion to Xiaomi and LOOKin follows their documented format, but has not been tested on real devices.
- 510 codes of the library, 421 of them in `climate/1087`, are truncated or malformed in the projects they come from and cannot be converted.

## Before you install

If you have another SmartIR, remove it first: they share the `smartir` domain and cannot coexist. **Back up your `custom_codes` directory before that.**

<!-- ha-marketplace:exclude-start -->
## Installation

### Marketplace

Since Home Assistant 2026.11, HACS is built in as the [Marketplace](https://www.home-assistant.io/integrations/marketplace), under *Settings > Marketplace*.

[![Open your Home Assistant and show this repository in the Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=charliejgallo&repository=DOMCOM-SmartIR&category=integration)

1. Press the button. As this repository is not in the catalog, Home Assistant offers to add it as a custom repository. This needs an administrator and a GitHub account connected to the Marketplace.
2. Install it and restart Home Assistant.
3. [Add your devices](#adding-a-device).

Without the button: in the Marketplace, choose *Add from link* and paste `https://github.com/charliejgallo/DOMCOM-SmartIR`.

New versions appear under *Settings > Updates*. Updating keeps your `custom_codes`.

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
<!-- ha-marketplace:exclude-end -->

## Device codes

The files in `codes` are replaced on every update. Put your own in `custom_codes/<climate|fan|media_player|light>/<number>.json`: that directory is kept, and it is read first, so it can also replace a file of the library. The format is described in [Codes syntax](docs/CODES_SYNTAX.md).

## Debug logging ##
In case of any issues, especially if you are going to open the issue, enable debug logging first and reproduce your isse.
```
    custom_components.smartir.climate: debug
    custom_components.smartir.fan: debug
    custom_components.smartir.media_player: debug
    custom_components.smartir.light: debug
```

## Tools

The `tools` directory helps you find, create and convert device files. You need the repository on your computer and Python 3, nothing else. The two web tools open a page in your browser and listen only on your own computer.

| I want to... | Tool |
| ------------ | ---- |
| know which device file matches my remote, without a receiver in Home Assistant | [IR code finder](#ir-code-finder) |
| make a file for an air conditioner that is not in the library | [Air conditioner file generator](#air-conditioner-file-generator) |
| rewrite a file in the format of another transmitter | [Device file converter](#device-file-converter) |
| bring new devices from the original SmartIR | [Upstream sync](#upstream-sync) |

First, capture a button of your remote with your transmitter: with Broadlink, the `remote.learn_command` action; with a Tuya blaster, its *Learn IR code* switch in Zigbee2MQTT.

> Copy long Tuya codes from Zigbee2MQTT, not from the Home Assistant sensor: a sensor state holds at most 255 characters and air conditioner codes are often longer.

### IR code finder

```bash
python3 tools/ir_code_finder_web.py
```

Paste a captured code and it looks for the same signal in the whole library, whatever format each file is stored in. In this example, a Tuya code of a Midea matches Broadlink files of Beko, Kaden, Lennox, Carrier and others that share the protocol:

![IR code finder showing 40 matches for a Midea code](docs/images/ir-code-finder.png)

1. Set the remote to a known state, for example *cool, 24 °C, low fan*, and capture it.
2. Paste the code and press **Search**. The format is detected on its own; searching all classes takes some seconds, less if you choose one.
3. Prefer a file whose **Command** matches the state you captured. The file number is the code of your device; click the row to see all its models.
4. Repeat with another state before deciding. Several files can share one signal and differ in the rest.

**Hits** is how many commands of that file resemble your code. With no results, lower **Min. similarity**: the protocol may still be the same. `tools/ir_code_finder.py` is the same tool in a desktop window (needs Tk).

### Air conditioner file generator

```bash
python3 tools/ac_generator_web.py
```

An air conditioner remote sends its complete state every time, so a file needs one code per combination of mode, fan and temperature. The generator asks for some of them, learns how the remote encodes each setting and works out the rest.

![Capture plan of the generator: 33 captures instead of 104](docs/images/ac-generator-plan.png)

1. Enter the temperature range and only the modes and fan speeds your remote really has.
2. Press **Make the capture plan** and capture the states it lists.
3. Fill in the verification captures too. They are not used to learn, only to check the result.
4. Press **Verify and generate JSON** and download the file.
5. Save it as `custom_codes/climate/<number>.json` and use that number when adding the device.

![Result of the generator with the verification passed](docs/images/ac-generator-result.png)

It was measured against 276 real air conditioners of the library: when its verification passed (147), it reproduced 97.3% of the combinations on average, 72% in the worst case. Try some combinations on the unit, and when verification fails, do not trust the file.

### Device file converter

```bash
python3 tools/convert_device.py codes/climate/1382.json 1382-tuya.json --to Tuya
```

Rewrites every code of a device file as `Base64` or `Hex` (Broadlink), `Tuya`, `Raw` (ESPHome, MQTT) or `Pronto` (Xiaomi, LOOKin). You do not need it to use a file with another transmitter, because the integration converts while sending. It is useful to share a file or to use its codes outside SmartIR.

### Upstream sync

```bash
git clone https://github.com/smartHomeHub/SmartIR.git /tmp/smartir-up
python3 tools/sync_upstream.py /tmp/smartir-up           # only reports
python3 tools/sync_upstream.py /tmp/smartir-up --apply   # imports
```

For maintainers. It compares the original project with this library, validates each new file and imports only those that pass, without overwriting a different device that has the same number. The result is in [UPSTREAM_SYNC.md](docs/UPSTREAM_SYNC.md); a few devices have another number here because theirs was taken.

### Shared modules

`ac_protocol.py` turns pulses into frames of bits and back, and `ac_generator.py` learns the encoding from the captures. The web tools use them, and you can import them in your own scripts.

## Coming from another SmartIR

From litinoveweedle/SmartIR the configuration and the device files are the same, and your devices [move to the interface](#moving-from-yaml).

From the original smartHomeHub/SmartIR:

1. Configuration *is* different! Do not use original configuration, refer to documentation for the proper syntax! Especially remove the `smartir:` section. I highly suggest to remove original SmartIR cnfiguration and create it from scratch based on configuration examples n the docs.
2. Codes *are* different! Please use codes maintained within this project. If you have custom codes, those will likely need some rework - check documentation for proper code files syntax. If your code file is not working enable debug logging and see the logs.
3. Code files placement *is* different! Please see following section before having nasty surprise!

## Development

```bash
python3 test_device_data.py codes/*/*.json   # validate the device files
cp -R codes custom_components/smartir/       # the component reads its codes from there (ignored by git)
python3 -m pytest tests                      # needs homeassistant, infrared-protocols and pytest
```

## Credits

- [smartHomeHub/SmartIR](https://github.com/smartHomeHub/SmartIR), by Vassilis Panos: the original project.
- [litinoveweedle/SmartIR](https://github.com/litinoveweedle/SmartIR), by Li Tin O've Weedle: the version this one starts from.
- Everybody who contributed device files to both projects.
- The Tuya code format was [documented by mildsunrise](https://gist.github.com/mildsunrise/1d576669b63a260d2cff35fda63ec0b5).

Distributed under the [MIT License](LICENSE), like both previous projects.

---

<!-- ha-marketplace:exclude-start -->
<p align="center">
  <a href="https://domcom.ar">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="docs/brand/domcom-logo-dark.svg">
      <img src="docs/brand/domcom-logo-light.svg" width="180" alt="DOMCOM">
    </picture>
  </a>
</p>
<!-- ha-marketplace:exclude-end -->

Maintained by [DOMCOM](https://domcom.ar): security, home automation and networks.
