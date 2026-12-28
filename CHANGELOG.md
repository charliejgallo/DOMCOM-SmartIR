# Changelog

3.0 is in its final tests before 3.0.0: beta 7 has what the
[audit of 28 December 2026](docs/AUDIT-3.0.0-beta.6.md) asked for, and beta 8
the rest of what it listed. They are used for some days before the release.

## 3.0.0-beta.8 (2026-12-28)

The rest of what the [audit of beta 6](docs/AUDIT-3.0.0-beta.6.md) listed,
sections 9.2 and 9.3. Checked on a computer, not on the devices.

The library:

- Taken out: 1,796 signals of 54 air conditioners. SmartIR uses the closest
  temperature that is left, and shows it.
  - 1105 (Daikin): the 416 that were cut short, nearly all of its dry and fan
    modes.
  - 1,280 at the end of a range that repeated the signal of the last
    temperature the unit takes, such as 10 to 17 degrees in cool.
  - 100 that sent another temperature.
- Taken out: the heat mode of 1684 (Mitsubishi Heavy), whose signals were from
  a Panasonic remote.
- 53 groups of temperatures that share a signal are left in five files (2780,
  1501, 1500, 1900 and 1085): nothing tells which one of each is right.

Sending:

- Fixed: two commands that arrive together, such as a temperature and a fan
  speed from two automations, are both kept. One of them was lost.
- Fixed: a fan that is swinging sends the speed when the speed changes. It
  sent the key of the swing again, which stops it on many remotes.
- Fixed: a media player showed the source just chosen only after the next
  change, since beta 7. It also showed one that it could not choose.
- Fixed: a light did not check its power sensor after turning on or off, as
  the other devices do.
- Fixed: with Home Assistant in Fahrenheit, an air conditioner in whole degrees
  Celsius was offered in steps of 2 °F, and some temperatures, such as 25 °C,
  could not be reached. The steps are of 1 °F.
- A Broadlink code that says to repeat itself is sent that many times by the
  other transmitters too (21 codes of four media players).
- The pauses over 65 ms are kept as they are for the emitters of ESPHome and
  Broadlink. The others still get the limit of the Tuya blasters.

Device files:

- A code longer than 50,000 characters, a signal of more than 4,000 timings or
  a timing over 2 seconds is refused; the largest of the library are several times
  smaller.
- Fan, light and media player files are checked: their commands must be codes.
  A file with a mistake is an invalid file instead of an error later on.
- The trial shows the texts of a file as they are, and a LOOKin only gets
  numbers or hexadecimal words in its address.
- The interface shows the brands as the tables do: Daikin where a file says
  Dalkin.

Moving from YAML:

- Two devices with the same `unique_id`: the second one gets a notice of its
  own. It was listed as moved, and was not.
- The name of an entity is no longer lost if the move fails halfway.

The project:

- 204 tests, 80 of them new: what each transmitter is asked to send, the
  settings of each kind of device, Fahrenheit and the power sensor.
- The tests also run on Home Assistant 2026.11.0, the oldest one allowed, and
  before a release is packed. The actions of GitHub are fixed to a commit.
- New: `SECURITY.md`, `CONTRIBUTING.md`, a form for a code that is wrong or
  missing, and `docs/FLIPPER_SOURCES.md` with the original file of each device
  converted from Flipper-IRDB.
- Documentation: the format of fan files, the texts left from the original
  project, the examples with codes that did not exist.

## 3.0.0-beta.7 (2026-12-28)

The fixes that came out of the [audit of beta 6](docs/AUDIT-3.0.0-beta.6.md),
section 9.1. Checked on a computer, not on the devices.

- Fixed: a signal that cannot be sent is now reported. The error reaches the
  interface and the automation that asked for it, and the device keeps the
  state it had; before, it was only written to the log. Broadlink, Xiaomi, MQTT,
  ESPHome, ZHA and LOOKin now wait for the answer, which they did not look at.
  A light no longer shows as on when its signal did not go out. An automation
  stops at a step that fails, unless it has `continue_on_error`. A blaster in
  Zigbee2MQTT answers after the message is published, so a signal that it
  rejects is still only seen in the log of Zigbee2MQTT.
- Fixed: a device file with a huge maximum temperature froze Home Assistant at
  every start. A temperature out of -100 to 500, or a maximum below the
  minimum, is now an invalid file.
- Fixed: with an `Infrared` emitter or ESPHome, the interface accepted the 14
  files in Xiaomi's own format and `fan/1175`, which they cannot send.
- Fixed: editing a device whose file is missing ended in an error. It now says
  so and lets you choose another code.
- Fixed: the trial always sent the same value of the RC5 and RC6 toggle, so a
  second press could be taken for a key held down.
- Fixed: a captured signal with a timing of zero ended the recognition of the
  remote with an unknown error. It is now a signal that could not be read.
- Fixed: nine air conditioners said Celsius and are in Fahrenheit (1044, 1105,
  1139, 1163, 1220, 1389, 2040, 2041 and 2220). The thermostat went from 62 °C
  to 86 °C.
- Taken out: `light/1040`, a template without any code, and the empty keys of
  `media_player/1002` (four sources) and `1161` (previous and next channel).
  The library has 736 files.
- The tests now fail on an empty signal. The notes of beta 6 said they did; they
  only checked that none was cut.
- Media player: the source shown changes once its signal went out.
- Documentation: the Zigbee2MQTT topic of the `UFOR11` examples, how to go back
  to 2.0.2, what a power sensor is, and two more limits of the conversion (the
  shortened pauses and the carrier).

## 3.0.0-beta.6 (2026-12-26)

A review of every code of the library. The repaired ones were checked on a
computer, not on the devices.

- Fixed: 455 good codes were rejected, with an error, by every transmitter except
  Broadlink: 421 of 1087 (Hitachi), 15 of 1321 (Haier) and some of 11 other
  files. They have more `=` at the end than they need.
- Fixed: with an `Infrared` transmitter, the radio codes of 9 files were sent as
  if they were infrared. They now report an error, as with the others.
- Fixed: files with a part missing in every signal, or in many of them: 7032
  (Panasonic), 7100 (Daikin), 7740 (Kelvinator) and 7523 (Hisense, 30 degrees).
- About 1,100 codes in 163 files were cut, had lost a pulse, were for another
  temperature or turned the unit off, such as the fan mode of 2161 (Lennox).
  They were rebuilt from the good ones of the same file or of another file for
  the same remote.
- 190 more could not be rebuilt and were taken out. SmartIR uses the closest
  temperature that is left.
- 1948 (Electra), 3660 (Teco) and 1621 (Tornado) now turn off: that code was
  damaged or was from another remote.
- Taken out: the dry mode of 9323 (Hisense), whose signals were from another
  remote, and the empty speeds of 7260 (Toshiba), which now use automatic.
- Added to the tests: that no signal of the library is cut.
- `tools/sync_upstream.py` no longer brings back the original version of a file
  that was corrected here.

## 3.0.0-beta.5 (2026-12-25)

- 115 more devices: 102 televisions, projectors and audio systems (3000 to 3101)
  and 13 lights (3000 to 3012), from the part of Flipper-IRDB published under
  CC0. Checked on a computer, not on the devices.
- 57 more devices that people had added to their own copies of SmartIR and never
  reached the original project: 44 air conditioners (9300 to 9343), 9 media
  players (3200 to 3208) and 4 fans (3200 to 3203). Checked on a computer, not
  on the devices; the damaged captures were taken out. Authors and original
  files in `docs/COMMUNITY_SOURCES.md`.
- 34 more models in 16 files that already worked for them, such as BGH BSE23CNS
  in 1394 (Midea).
- Two air conditioners from Argentina, generated from their protocols instead of
  captured: Noblex (9344) and BGH, Hisense and Tadiran (9345), with all their
  modes, fan speeds and swing. Checked on a computer, not on the devices. In
  9345 the same signal turns the unit on and off.
- New tool, `tools/convert_flipper.py`: converts a Flipper Zero remote (`.ir`)
  into a media player or a light. It also serves to use, on your own, the
  remotes of Flipper-IRDB that have no licence and are not included here.
- The library has its own section, `docs/CODES.md`: how to find a code, index by
  brand, protocols and origin. The tables of each type now also say the protocol
  and what each file can do (modes, temperatures, fan speeds, sources...).
- New TV: Top House, remote 498TH2 (1680), with channels, numbers and arrows.
- Fixed: the commands made of several codes, such as HDMI in 1300 (OKI) or
  channel 11 in 1000 (Philips), were sent without a pause between them, except
  with Broadlink. They now wait the *Delay between signals* of the device.
- The remotes that change a bit with every press (RC5 and RC6: Philips, Sky and
  others) are now imitated: that bit alternates each time a code is sent. With
  it always the same, some devices take a second press for a key held down.
  Experimental: not tried yet on a real device.

## 3.0.0-beta.4 (2026-12-25)

- Recognising the remote also reads Sony, Philips, Sky and Xiaomi remotes,
  and many fans. Some of them could not be read, and in others different keys
  were taken for the same one.
- It also tells apart the temperatures of the Fisher, Viomi and most of the
  Xiaomi air conditioners, which looked the same.

## 3.0.0-beta.3 (2026-12-24)

- Fixed: with Zigbee2MQTT emitters, the codes that end with a long pause were
  rejected and nothing was sent, such as 1390 and 1832 (Midea). It affected
  devices added from the interface or moved to it from YAML.

## 3.0.0-beta.2 (2026-12-24)

- 54 more air conditioner files, 562 device files in all. 37 come from
  smartHomeHub/SmartIR: most had been left out because of buttons or modes that
  this integration does not have, and are now adapted without changing any
  signal. The other 17 come from open pull requests of the two original projects.
- 1298 (Fujitsu) turns on from off; 1136 (Mitsubishi Electric) has swing; 1700
  (Electrolux) and 1142 (Mitsubishi Electric) have dry mode and fan speeds.

## 3.0.0-beta.1 (2026-12-24)

Experimental: used with air conditioners and Tuya blasters in Zigbee2MQTT, and
not yet tested on real TVs, fans, lights or other emitters. Make a backup before updating.

- Devices are added, edited and removed from the Home Assistant interface,
  without editing YAML or restarting. The codes can be searched by manufacturer
  and tried, one after another, before saving. If there is an infrared receiver,
  the remote itself can be recognised.
- The modes and the temperatures shown for an air conditioner can be limited, for
  codes that offer more than the equipment has, such as heating.
- Devices set up in YAML move to the interface on their own, with their names,
  identifiers and settings; a repair notice tells when their YAML can go. The
  ones without a `unique_id` keep working from YAML.
- Codes can be sent through any infrared emitter entity of Home Assistant
  (`controller_type: Infrared` in YAML).
- The temperature and humidity sensors of the room are suggested.
- Devices added from the interface keep working when their emitter or their
  sensors are renamed.

## 2.0.2 (2026-12-24)

- Icon of the integration.

## 2.0.1 (2026-12-24)

- Installation instructions and button for the Marketplace, which replaces HACS since Home Assistant 2026.11.
- Categories and connectivity in the manifest, used by the Marketplace filters.

## 2.0.0 (2026-12-24)

First version of DOMCOM-SmartIR, based on litinoveweedle/SmartIR 1.19.1 and its later changes up to commit `cbccf9c`. Requires Home Assistant 2026.11.

### Added

- Universal conversion between Broadlink (Base64 and Hex), Pronto, Raw and Tuya codes when sending. The transmitter is chosen only by `controller_type`.
- 91 device files from smartHomeHub/SmartIR, and updates to 15 existing ones, with `tools/sync_upstream.py`.
- `climate/1502`: old cooling-only Sanyo with a 40-bit protocol, decoded from captures and tested on the unit.
- Tools to find a captured code, generate air conditioner files and convert device files.
- Tests of the converter, the frame decoder and the four platforms.
- The current temperature and humidity are read at startup instead of waiting for the sensor to change.

### Changed

- Climate uses `native_temperature_unit`, `native_current_temperature` and `native_target_temperature`. The previous names stop working in Home Assistant 2027.11.
- The `hvac_mode` property of a climate device is `off` while it is off, as Home Assistant expects. The `hvac_mode` attribute still has the last mode used.
- Media player keys no longer send the power code first.

### Fixed

- Fans and media players had no name, no unique ID and no supported features, so no service worked on them. Lights had no name or unique ID.
- `climate.toggle` always turned the device off.
- Turning a new climate device on or off failed until a mode had been selected once.
- Lights without color temperature (NEC `1020` and `1021`) failed to load.
- Commands made of several codes only worked with Broadlink, and never as a media player source.
- The direction of a fan was not restored after a restart.
- With the device assumed off, a media player key sent the "off" code.
- Power sensors raised an error on fans, lights and media players.
- Codes without base64 padding, and Tuya codes labelled `Raw`, can be converted.
- The generator misread remotes that repeat the frame after a short pause (Midea, Samsung and others), above all when captured with a Tuya blaster.
- Requests to a LOOKin remote had no timeout.
- The listeners of an entity are released when it is removed.

### Removed

- GitHub workflows that depended on third-party actions with write access. One of them, `tj-actions/changed-files`, was compromised in 2025.
