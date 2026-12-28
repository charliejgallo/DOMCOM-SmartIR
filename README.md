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
  <a href="#guide-to-version-30">Guide to 3.0</a> ·
  <a href="#supported-transmitters">Supported transmitters</a> ·
  <a href="#credits">Credits</a>
</p>
<!-- ha-marketplace:exclude-end -->

# DOMCOM-SmartIR

Home Assistant integration that controls **climate**, **media player**, **fan** and **light** devices through infrared transmitters, using one library of device codes with *any* supported transmitter.

This is a fork of [litinoveweedle/SmartIR](https://github.com/litinoveweedle/SmartIR), itself a fork of the original [smartHomeHub/SmartIR](https://github.com/smartHomeHub/SmartIR). See [Credits](#credits).

Requires Home Assistant **2026.11** or newer.

> [!IMPORTANT]
> **Version 3.0, set up from the interface, is in its final tests before it becomes the stable version.** It was [audited on 28 December 2026](docs/AUDIT-3.0.0-beta.6.md): the conversion of the codes, the library, everything new in 3.0 and security. The audit found the base sound, and what it asked for before 3.0.0 is fixed in 3.0.0-beta.7, which is now in daily use for some days before the release.
>
> It has been used with air conditioners, one TV and Tuya blasters in Zigbee2MQTT; fans, lights and other emitters have not been tested on real equipment yet. Make a backup before updating and keep your YAML until you are sure. If something fails, [tell us in an issue](https://github.com/charliejgallo/DOMCOM-SmartIR/issues).
>
> Until then it is published as a pre-release, so the Marketplace installs 2.0.2, configured in YAML, unless you [ask for the pre-release](#installing-the-pre-release).

<!-- ha-marketplace:exclude-start -->
[![Open your Home Assistant and show this repository in the Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=charliejgallo&repository=DOMCOM-SmartIR&category=integration)
<!-- ha-marketplace:exclude-end -->

## What this fork adds

- **Set up from the interface.** Devices are added, changed and removed in *Settings > Devices & services*, without YAML or restarts. You can try a code before saving it.
- **Recognises your remote.** With an infrared receiver, press a key and it shows the codes that match.
- **Shows only what your equipment has.** Remove the modes it lacks and limit its temperatures.
- **Any code, any transmitter.** In the other versions a device file only works with the controller it was written for. Here the code is converted when it is sent: a file with Broadlink codes works on an ESPHome node or on a Tuya UFO-R11 / ZS06 blaster, with no manual conversion.
- **More devices.** The library joins the files of both previous projects, of their pull requests and of the copies that other people keep, and TVs, audio systems, projectors and lights from Flipper-IRDB: 736 device files (511 climate, 173 media player, 31 fan, 21 light). See [the library](docs/CODES.md).
- **Current Home Assistant.** Uses the `native_*` climate properties; the old ones stop working in 2027.11.
- **Fixes**, among them fans and media players, which are broken in the current code of the project this starts from. See the [changelog](CHANGELOG.md).
- **Tools** to identify a captured code, build a whole air conditioner file from a few captures, convert files and Flipper Zero remotes, and bring new devices from the original project.

## Guide to version 3.0

- [Before you start](#before-you-start)
- [Adding a device](#adding-a-device)
- [Recognising the remote](#recognising-the-remote)
- [Trying the code](#trying-the-code)
- [Name, sensors and advanced settings](#name-sensors-and-advanced-settings)
- [Modes and temperatures](#modes-and-temperatures)
- [Changing or removing a device](#changing-or-removing-a-device)
- [Moving from YAML](#moving-from-yaml)
- [When something does not work](#when-something-does-not-work)

### Before you start

Version 3.0 has to be [installed as a pre-release](#installing-the-pre-release).

You need something that sends infrared, already working in Home Assistant and pointing at the equipment. The easiest are the ones that appear as an [infrared emitter](https://www.home-assistant.io/integrations/infrared/), such as a Tuya blaster in Zigbee2MQTT. The [others](#supported-transmitters) are set up by hand in the same screens.

Put the emitter in its area (*Living room*, for example): the name and the sensors of the new device are suggested from it.

### Adding a device

[![Open your Home Assistant and start setting up DOMCOM-SmartIR](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=smartir)

Or go to *Settings > Devices & services > Add integration* and choose **DOMCOM-SmartIR**.

**1. Choose what you want to control.** Each device is added separately.

<img src="docs/images/interface-type.png" width="410" alt="What do you want to control: air conditioner, TV or audio, fan, light">

**2. Choose the emitter.** The list has every infrared emitter Home Assistant knows. If yours is missing, turn on *My transmitter is not in the list* and fill in its settings, the same ones YAML uses.

<img src="docs/images/interface-emitter.png" width="410" alt="Choosing the infrared emitter of the living room">

**3. Choose how to find the code.** The code is the number of the file that holds the signals of your equipment.

<img src="docs/images/interface-source.png" width="410" alt="How do you want to find the code: recognise my remote, by manufacturer and model, by number">

- **Recognise my remote** compares a signal of your remote with the whole library. It only appears if Home Assistant has an infrared receiver. See [below](#recognising-the-remote).
- **By manufacturer and model** lets you type part of the name to find the brand, and then lists its codes. If your model is not there, try the others of the brand: many models share a remote.
- **I know the number of the code** is for a number you already have, also one of [your own files](#device-codes).

<img src="docs/images/interface-manufacturer.png" width="410" alt="Searching for a manufacturer by typing part of its name">

**4. Try it** and, when it works, give it a name. Both steps are explained below.

<img src="docs/images/interface-result.png" width="410" alt="The finished air conditioner: 24 degrees, cooling, with the temperature and humidity of the room">

### Recognising the remote

If the emitter you chose has a receiver too, that is the one it uses. Otherwise it asks which one. The remote does not have to be near the equipment: you can take it to any receiver, by choosing the emitter of that device.

1. Set the remote to a state you can recognise, for example *cool* at 24°.
2. Choose **Recognise my remote**. If the receiver has a button to learn codes, it is pressed for you.
3. Bring the remote close to the receiver and press a key once, within 30 seconds. An air conditioner remote sends its whole state with any key, so the fan key is a good one: it leaves the mode and the temperature as they were.

<p>
  <img src="docs/images/interface-listening.png" width="410" alt="Waiting for a signal of the remote">
  <img src="docs/images/interface-found.png" width="410" alt="Remote recognised: three codes hold the signal">
</p>

4. Choose **See the codes**. Each one shows what your signal means in it. Pick one that says the same as the screen of your remote; the ones that cover more settings go first.

<img src="docs/images/interface-codes.png" width="640" alt="Three recognised codes, each with the mode, fan speed and temperature of the signal">

**Why there are several.** Many brands use the same protocol, so one signal can be in dozens of files: a Midea appears in about 40, also of other brands. To choose among them:

- **Capture another signal** with a different mode, fan speed or temperature. Only the codes that hold most of your signals stay in the list.
- Compare the fan speeds. The same signal may be *low* in one file and *level 2* in another.
- Try them one after another. *Go to the next code* moves only through the recognised ones.

For a TV or an audio system, volume up is a good key.

A few remotes use a kind of signal that cannot be recognised. Look for those by manufacturer.

### Trying the code

Nothing is saved yet. The screen says which code it is and what *Turn on* is going to send.

<img src="docs/images/interface-sent.png" width="410" alt="Signal sent: turn on, turn off, use this code, go to the next code">

- **Turn on** and **Turn off** send the real signal at that moment.
- **Go to the next code** when the equipment does not respond.
- **Use this code** when it does, or to skip the trial.

Turning on and off is not the whole test, because several codes may share those signals. After saving, try the modes and the fan speeds; you can change the code later without losing the device.

### Name, sensors and advanced settings

For an air conditioner, the temperature and humidity sensors are suggested when it is clear which ones belong to the emitter or to its area. You can choose others or leave them empty.

<img src="docs/images/interface-details.png" width="410" alt="Name, temperature sensor, humidity sensor and power sensor">

| Setting | What it is for |
| ------- | -------------- |
| Temperature sensor, humidity sensor | Shown as the current temperature and humidity of the air conditioner |
| Power sensor | Infrared has no answer: with an on/off sensor, for example a helper that follows the power the equipment draws, Home Assistant knows when it was turned on or off with its own remote |
| Modes to show, minimum and maximum temperature | [Limit what an air conditioner offers](#modes-and-temperatures) |
| Delay between signals | Pause between the keys of a sequence, such as the digits of a channel. Raise it if the equipment misses some of them |
| Delay of the power check | How long to wait before looking at the power sensor |
| Keep the settings after using the remote | Whether to show the last known settings when it was turned on with the remote |
| Source names | For TVs and audio: a new name for each source, or an empty one to hide it |

### Modes and temperatures

A code often has more than your equipment, such as heating in a unit that only cools. Open *Advanced settings* to remove modes and to change the lowest and highest temperature Home Assistant shows.

<img src="docs/images/interface-advanced.png" width="410" alt="Advanced settings with the heat mode removed">

This does not change the code: mark the mode again and it comes back.

### Changing or removing a device

In *Settings > Devices & services > DOMCOM-SmartIR*, the gear of each device changes its sensors and settings, its code or its emitter. Changes apply at once, without restarting. To remove it, use its three-dot menu.

<img src="docs/images/interface-devices.png" width="640" alt="Devices of DOMCOM-SmartIR, each with its gear">

<img src="docs/images/interface-change.png" width="410" alt="What do you want to change: sensors and settings, code, emitter">

You can rename the emitter or the sensors: the device keeps working.

### Moving from YAML

Devices set up in YAML move to the interface on their own the first time you start version 3.0. They keep their name, entity, area, history and settings, so your dashboards and automations do not change.

<img src="docs/images/interface-repair.png" width="410" alt="Notice: SmartIR devices can be removed from YAML">

1. A notice in *Settings > Repairs* lists the devices that moved. What YAML says about them is no longer used.
2. Use them for some days. To be able to go back to 2.0.2, keep your YAML until you are sure.
3. Remove their `platform: smartir` blocks and restart Home Assistant. The notice goes away.

- A device needs a `unique_id` to move. Without one it keeps working from YAML, and another notice says so. Add a different one to each device and restart.
- A Tuya blaster set up with `UFOR11` starts using its infrared emitter, when there is no doubt about which one it is. If not, it keeps its topic.

### Going back to 2.0.2

The sure way is the backup you made before updating: restoring it brings back 2.0.2, your YAML and your devices as they were.

Without a backup (these steps have not been tried on a real installation):

1. Put the `platform: smartir` blocks back in your YAML, if you had removed them. A device added from the interface has to be written there too. If it sends through an `Infrared` emitter, give it one of the [transmitters](#supported-transmitters) that 2.0.2 has, such as `UFOR11` with the topic of the blaster.
2. In *Settings > Devices & services > Marketplace*, turn off the **Pre-release** switch of DOMCOM-SmartIR. Then replace the folder `custom_components/smartir` with the content of `smartir.zip` from the [2.0.2 release](https://github.com/charliejgallo/DOMCOM-SmartIR/releases/tag/v2.0.2), keeping your `custom_codes`.
3. Restart Home Assistant.

2.0.2 cannot load the devices of the interface: they stay in *Settings > Devices & services* with an error, and work again if you return to 3.0.

You can still write devices in YAML; the variables are described for [climate](docs/CLIMATE.md), [media player](docs/MEDIA_PLAYER.md), [fan](docs/FAN.md) and [light](docs/LIGHT.md). Those with a `unique_id` move as well.

### When something does not work

| What happens | What to do |
| ------------ | ---------- |
| *Recognise my remote* does not appear | Home Assistant has no infrared receiver. Search by manufacturer, or use the [IR code finder](#ir-code-finder) |
| *No signal arrived* | Bring the remote closer, a few centimetres away, and press the key after the circle appears |
| *No code holds this signal* | Try another mode or temperature. If none is found, [make a file](#air-conditioner-file-generator) for your air conditioner |
| *The signal could not be read* | Try from a little farther. If it repeats, the remote uses a signal that cannot be recognised |
| The signal is sent but the equipment does not respond | Check that the emitter points at it, and go to the next code |
| *This code cannot be sent by the chosen transmitter* | It is a radio code or an own format of another device. Choose another code |
| A TV misses the second of two equal digits, such as channel 11 | Raise *Delay between signals* in *Advanced settings* |
| It turns on, but some mode or speed is wrong | Change the code, or remove that mode in *Advanced settings* |

If it still fails, [open an issue](https://github.com/charliejgallo/DOMCOM-SmartIR/issues) with the version, the emitter, the code, what you expected and what happened, and the [debug log](#debug-logging).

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
- Files with Xiaomi's own compressed `Raw` format only work with a Xiaomi, and `fan/1175`, written for Tasmota, only with MQTT.
- The repeat count stored in a few Broadlink codes is not carried over to other transmitters.
- Conversion to Xiaomi and LOOKin follows their documented format, but has not been tested on real devices.
- Philips, Sky and other remotes (RC5 and RC6) change a bit with every press, and SmartIR does the same. It is not done with codes that the file stores as `Pronto` or as a `Raw` list of numbers: those are always sent as they are.
- A pause longer than 65 ms is shortened to that when the signal goes out through an `Infrared` emitter or a Tuya blaster, which cannot hold more. It is the pause most codes end with, where it changes nothing, and in about 10,000 codes of 173 files also the one between two messages. The messages themselves are never touched.
- The carrier is always 38 kHz, except for the codes stored as `Pronto`, which say their own: the other formats do not record it. Sony remotes use 40 kHz, and RC5 and RC6 use 36 kHz, which receivers normally accept.
- Two codes of the library are damaged in the project they come from: `reverse` at the lowest speed in `fan/1000` cannot be read, and the left arrow in `media_player/1380` is one byte short.

## Before you install

If you have another SmartIR, remove it first: they share the `smartir` domain and cannot coexist. **Back up your `custom_codes` directory before that.**

<!-- ha-marketplace:exclude-start -->
## Installation

### Marketplace

Since Home Assistant 2026.11, HACS is built in as the [Marketplace](https://www.home-assistant.io/integrations/marketplace), under *Settings > Marketplace*.

[![Open your Home Assistant and show this repository in the Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=charliejgallo&repository=DOMCOM-SmartIR&category=integration)

1. Press the button. As this repository is not in the catalog, Home Assistant offers to add it as a custom repository. This needs an administrator and a GitHub account connected to the Marketplace.
2. Install it and restart Home Assistant.
3. Add your devices: [from the interface](#adding-a-device) with version 3.0, or in YAML with 2.0.2.

#### Installing the pre-release

Version 3.0 is not offered until you ask for it:

1. Install DOMCOM-SmartIR as above.
2. In *Settings > Devices & services > Marketplace*, open the device *DOMCOM-SmartIR*.
3. Enable its **Pre-release** entity, which comes disabled, and turn on the switch.
4. Install the update that appears in *Settings > Updates* and restart Home Assistant.

#### Without the button

In the Marketplace, choose *Add from link* and paste `https://github.com/charliejgallo/DOMCOM-SmartIR`.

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

Each kind of remote is a file with a number: that number is what you choose when adding a device. The library has 736, and these pages list them all:

| Page | What is in it |
| ---- | ------------- |
| **[The code library](docs/CODES.md)** | How to find yours, index by brand, protocols, and where the files come from |
| [Air conditioners](docs/CLIMATE_CODES.md) (511) | Number, brand, models, protocol, modes, temperatures, fan speeds, swing and origin |
| [TVs, audio and video](docs/MEDIA_PLAYER_CODES.md) (173) | Number, brand, models, protocol, power, volume, channels, sources and origin |
| [Fans](docs/FAN_CODES.md) (31) | Number, brand, models, protocol, speeds, oscillation, direction and origin |
| [Lights](docs/LIGHT_CODES.md) (21) | Number, brand, models, protocol, power, brightness, colour temperature and origin |

If yours is not there, you can [capture it](#air-conditioner-file-generator), [convert it from a Flipper Zero](#flipper-zero-remotes) or [write the file](docs/CODES_SYNTAX.md).

### Your own files

The files in `codes` are replaced on every update. Put your own in `custom_codes/<climate|fan|media_player|light>/<number>.json`: that directory is kept, and it is read first, so it can also replace a file of the library. The format is described in [Codes syntax](docs/CODES_SYNTAX.md).

## Debug logging

In *Settings > Devices & services > DOMCOM-SmartIR*, choose *Enable debug logging* in the three-dot menu, reproduce the problem and disable it: Home Assistant downloads the log. Look through it before sharing it.

For devices in YAML, add this to `configuration.yaml`:

```yaml
logger:
  logs:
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
| use a Flipper Zero remote (`.ir`) of a TV, an audio system or a light | [Flipper Zero remotes](#flipper-zero-remotes) |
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

### Flipper Zero remotes

```bash
python3 tools/convert_flipper.py Remote.ir 9100.json --manufacturer Sony --model "RM-ED011 (remote)"
```

Converts a Flipper Zero remote (`.ir`) into a media player, or into a light with `--type light`. It reads the buttons stored by protocol (NEC, Samsung, RC5, RC6, Sony, Kaseikyo, Pioneer and RCA) and the raw ones, and says which ones it leaves out and why.

| Option | What it is for |
| ------ | -------------- |
| `--manufacturer`, `--model` | How the device appears in the list. `--model` can be repeated |
| `--type light` | Makes a light instead of a media player |
| `--to` | Format of the codes: `Base64` (the default), `Tuya` or `Raw`. Any of them works with every transmitter |
| `--repeats 1` | Adds the repeat frame of NEC, for the few devices that ignore a signal without it |

Save the result as `custom_codes/media_player/<number>.json` or `custom_codes/light/<number>.json` and use that number when adding the device. The buttons without an equivalent in Home Assistant become sources of the media player. In a light they stay in the file, but Home Assistant does not show them.

It does not convert air conditioners, which need one code per combination: use the [generator](#air-conditioner-file-generator). Nor fans with only a "next speed" button.

**Is your device missing here?** [Flipper-IRDB](https://github.com/Lucaslhm/Flipper-IRDB) has about 1,800 more remotes. We do not include them because they were added before August 2025, when the project adopted its CC0 licence, and have none. If yours is there, you can convert it for your own use:

1. Find the `.ir` file of your device in Flipper-IRDB, by type and brand, and download it.
2. Convert it with the command above, with a number that the library does not use.
3. Copy the result to `custom_codes` in your Home Assistant and add the device by its number.

Please do not send us those files: we can only add the ones whose licence allows it, or the codes that you capture from your own remote.

### Air conditioners from a protocol

```bash
pip install infrared-protocols
python3 tools/generate_climate.py noblex codes/climate/9344.json
```

For maintainers. It writes a whole air conditioner file without captures, with the signals that [infrared-protocols](https://github.com/home-assistant-libs/infrared-protocols), the MIT library of Home Assistant, builds for each mode, fan speed, swing and temperature. It knows `noblex` and `hisense_arg` (Hisense, BGH and Tadiran from Argentina).

### Code tables

`tools/build_code_tables.py` writes the tables of [the code library](docs/CODES.md) from the device files, and recognises the protocol of each one. Run it after adding or changing a file, and update the totals above: the tests fail if they are out of date.

```bash
python3 tools/build_code_tables.py
```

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
- [Flipper-IRDB](https://github.com/Lucaslhm/Flipper-IRDB) and its contributors: 102 media players and 13 lights, published under CC0 1.0.
- The authors of the 57 devices taken from copies of SmartIR, listed in [COMMUNITY_SOURCES.md](docs/COMMUNITY_SOURCES.md).
- [infrared-protocols](https://github.com/home-assistant-libs/infrared-protocols) and the ESPHome contributors Alejandro Galfrascoli (Noblex) and arpena (Hisense and BGH from Argentina), who worked out the protocols of 9344 and 9345.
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
