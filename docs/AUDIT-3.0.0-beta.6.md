# Audit of DOMCOM-SmartIR 3.0.0-beta.6

| | |
|---|---|
| Date | 2026-12-28 |
| Version audited | `v3.0.0-beta.6` (commit `5d7f0fa`, branch `master`) |
| Purpose | Decide whether 3.0 is ready to leave beta |
| Scope | Conversion engine, code library, the features added in 3.0, security, tests and CI, documentation |
| Follow-up | The nine items of [section 9.1](#91-before-300) were fixed in 3.0.0-beta.7, published the same day: see the [changelog](../CHANGELOG.md). That version is in its final tests, in daily use, before 3.0.0. What sections 9.2 and 9.3 list was done afterwards, except the settings of the repository (protecting `master` and secret scanning): see "Unreleased" in the changelog. The rest of this report describes beta 6 as it was published |

## 1. Verdict

**The base is sound. 3.0 can leave beta after one more short beta that fixes the
nine items of [section 9.1](#91-before-300).** None of them is a design problem;
each is a small, local change.

What supports that:

- **Conversion is correct.** Every one of the 210,074 codes of the library that
  can be read as timings was converted to the four formats and read back. The
  largest difference was 15 µs, which is the rounding of the formats themselves.
  Decoders written separately for this audit agree with the project's.
- **No critical or high security finding.** No code execution, no path
  traversal, no download at run time, no secret in the repository or its
  history. A device file cannot choose which service, topic or host is called.
- **No critical defect in the 3.0 code.** The setup from the interface, the move
  from YAML, the trial, the recognition of the remote and the RC5/RC6 toggle do
  what they say. Three medium and four low defects were found in them.
- **CI is green**: 111 tests pass on Home Assistant 2026.12.3, plus hassfest,
  the Marketplace check and CodeQL.

What does not support it yet:

- **A send that fails is not reported** (finding A-1). This comes from the
  original project, but it is the weakest point of the integration in daily use.
- **The library is community data.** About 0.2 % of the air conditioner signals
  send a temperature other than the one they are filed under, nine files state
  the wrong temperature unit, and one file has two modes that are cut short.
- **Most of it was checked on a computer, not on devices.** See
  [section 2.3](#23-what-was-not-verified).

### Findings by severity

| | High | Medium | Low | Info |
|---|---|---|---|---|
| Integration code (A) | 1 | 4 | 6 | 3 |
| Security (S) | 0 | 1 | 6 | 3 |
| Code library (L) | 0 | 2 | 2 | 5 |
| Documentation (D) | 1 | 6 | 5 | 0 |

High means that users will meet wrong behaviour. Medium is a defect in a case
that is less common, or a robustness gap. Low is minor. Info needs no action.

## 2. Method

### 2.1 How it was done

The audit was made with Claude, an AI model, at the request of the maintainer.
It is **not a third-party audit**: the same assistant helped to write 3.0. To
compensate for that:

- Three review passes (security, correctness of the 3.0 code, documentation)
  were run by separate agents that had the repository but none of the
  development history. Their findings were then checked again against the
  code, and the main ones reproduced, before being included here.
- The library and the converter were measured with scripts written for this
  audit, which use decoders of their own for Broadlink, Tuya and Pronto and do
  not rely on the project's tests.
- Nothing in the repository was changed during the audit.

### 2.2 What was measured

| Area | What was done |
|---|---|
| Conversion | All 213,102 command entries decoded, converted to Base64, Tuya, Pronto and Raw, and read back; a sample of 32,763 decoded with independent decoders, and 65,526 conversions of them read with those decoders; timings compared with the nominal ones of NEC |
| Library | Structure of the 737 files; for the 511 air conditioners, a vote per bit to find the cells whose signal does not match their temperature, mode or fan speed; duplicated, empty, cut and irregular signals; tables with holes |
| Recognition | 85 files of the four types, with simulated noise (3 % and ±60 µs), searched in the whole library |
| RC5/RC6 | The 668 codes of that kind, rewritten with both values of the toggle |
| Code | All of `custom_components/smartir/*.py` (4,820 lines) and `tests/*.py` read; defects reproduced with scripts |
| Security | All the Python, the workflows and the settings read; history of the fork searched for secrets; converters fuzzed with 400,000 random inputs |
| Tests and CI | The last runs on GitHub, the CodeQL alerts and the settings of the repository |
| Documentation | Every statement of the README, the changelog and `docs/` compared with the code, the files and the tags |

### 2.3 What was not verified

- **No signal was sent to a device.** The maintainer has 3.0 in daily use with
  four air conditioners and one TV through Tuya ZS06 blasters (Zigbee2MQTT),
  and confirmed that they work with beta 6. Everything else in this report was
  checked on a computer.
- **Transmitters other than `Infrared` over Zigbee2MQTT** (Broadlink, Xiaomi,
  LOOKin, ESPHome, ZHA, generic MQTT) were not tried on hardware in this fork.
- **The RC5/RC6 toggle** has not been tried on a real Philips or Sky device.
- **The minimum Home Assistant version**, 2026.11.0, is not tested: CI installs
  the latest one.
- **The tests could not be run locally** (Home Assistant is not installed on
  the audit machine). The result quoted is the one of GitHub Actions.
- Whether the frontend renders the text of a step as Markdown (S-2) and how
  Zigbee2MQTT discovery fills the registry (A-9) need a running system.

## 3. Conversion engine

`code_converter.py` turns every stored format into a list of microseconds and
writes any other format from it. This is the core of the "any code with any
transmitter" promise.

### 3.1 Results

| Check | Result |
|---|---|
| Entries in the library | 213,102 |
| Empty | 14 |
| Cannot be read as timings, by design | 3,013: Xiaomi's own format (2,942, in 14 files), radio (64, in 9 files), a Tasmota payload (7, in `fan/1175`) |
| Corrupt | 1 (`fan/1000`, `reverse/lowest`) |
| Read as timings | 210,074 |
| Round trip to Tuya and Raw | Exact |
| Round trip to Broadlink | Worst difference 15 µs (one unit is 30.45 µs) |
| Round trip to Pronto | Worst difference 13 µs (one unit is 26.3 µs at 38 kHz) |
| Independent decoders against the project's | 32,763 of 32,763 agree, within 0.5 µs |
| What the project writes, read by the independent decoders | 65,526 of 65,526 agree |
| Scale: leader of the 252 Broadlink files with NEC timing | Median 9,014 µs and 4,507 µs; nominal 9,000 and 4,500 |
| Errors raised by 400,000 random inputs | Only `ValueError` and `IndexError`; no hang |

The scale check matters because a well-known library uses a different length
for the Broadlink unit (32.84 µs), which would stretch every signal by 8 %. The
project uses 8192/269 = 30.45 µs, and the library confirms it.

Codes labelled `Raw` that are really Tuya codes (the files written for
`UFOR11` and `ZHA`) are told apart correctly: all 5,287 of them are read as
Tuya, and none of the Xiaomi or MQTT ones.

### 3.2 What the conversion changes

These are properties of the design, not errors, but they should be written
down ([D-6](#8-documentation)).

- **Pauses longer than 65.5 ms are shortened** for Tuya blasters and for every
  `Infrared` emitter, because Tuya holds each timing in 16 bits. In 168,340
  codes the only such pause is the last one, which has no effect. In 10,068
  codes of 173 files there is one between two frames; all but two are between
  65 and 120 ms. The frames themselves are not touched. No device is known to
  depend on that pause, but it has not been tried (A-8).
- **The carrier is always 38 kHz**, except for Pronto codes, which state their
  own. Broadlink, Tuya and raw lists do not record it. Sony remotes use 40 kHz
  and RC5/RC6 use 36 kHz; receivers normally accept the difference.
- **The repeat count of a Broadlink packet is not carried** to other
  transmitters. It is used by 21 infrared codes in four files
  (`media_player` 1160, 1180, 1181 and 1182), which go out once instead of six
  times (A-11).

## 4. Code library

737 files: 511 air conditioners, 173 media players, 31 fans and 22 lights.
Every file is valid JSON and passes the validator.

### 4.1 Findings

| Id | Severity | Finding |
|---|---|---|
| L-1 | Medium | **Nine air conditioner files say Celsius and hold Fahrenheit**: 1044, 1105, 1139, 1163, 1220, 1389, 2040, 2041 and 2220 have `"temperatureUnit": "C"` and a range such as 62 to 86. With Home Assistant in Celsius the thermostat goes from 62 °C to 86 °C; in Fahrenheit, the values are converted again. They come from the original project. The fix is one line in each. |
| L-2 | Medium | **`climate/1105` (Daikin): the dry and fan modes are cut short.** 416 of its 1,033 signals, all in those two modes, have 160 to 224 timings instead of 320 and carry 79 to 111 bits instead of 152. The unit will not accept them. |
| L-3 | Low | **About 424 signals in 47 files send another temperature** than the one they are filed under (0.21 % of the cells). 224 are identical to the signal of another temperature of the same column; 232 carry the temperature bits of another one (the two groups overlap). Three were checked by hand: in 1163 (Carrier) 86 °F is the same signal as 83 °F, in 1360 (Springer) 21 °C is the same as 22 °C, and in 1182 (Gree) dry at 16 °C carries the bits of 30 °C. Lists in the [appendix](#appendix-a-signals-filed-under-the-wrong-temperature). |
| L-4 | Low | **14 entries are empty**: all 8 of `light/1040`, which is a template without codes and is counted as one of the 22 lights; 4 sources of `media_player/1002`; 2 keys of `media_player/1161`. |
| L-5 | Info | In 45 files, 1,284 cells at the low or high end of the range repeat the signal of their neighbour: the file offers a range wider than the unit takes (for example 10 to 18 °C all send 18). The unit does what the remote would do; the thermostat shows a temperature that is not the real one. |
| L-6 | Info | The tables have holes: 1,763 temperatures of the declared range are missing in 111 files, and in 59 files a declared fan speed is missing under some mode. SmartIR then uses the closest temperature, or another speed, and shows the one it used. |
| L-7 | Info | 886 signals in 55 files have an irregular shape (extra or partial frames next to a whole one). 416 are those of L-2. The rest are captures with a repeated or damaged copy; most will work, because a whole frame is there. |
| L-8 | Info | Three files have one code under two different keys: `media_player/1660` (`pad_left` and `pad_right`), `media_player/1380` (`UP` and `DOWN`), `media_player/1120` (`nextChannel` and `volumeUp`, `previousChannel` and `volumeDown`). The first two look like mistakes. |
| L-9 | Info | 24 files only work with the transmitter they were written for: 14 in Xiaomi's own format, 9 radio files (Broadlink) and `fan/1175` (MQTT). The tables mark the first two groups; `fan/1175` is listed as NEC without a mark. |

### 4.2 What is sound

- No signal has a timing shorter than 100 µs, and none is longer than 2 s
  except four of `climate/1684`.
- The repairs announced in beta 6 are in place: the codes with extra `=` are
  read (7,257 entries in 27 files have padding to spare), 7032, 7100, 7740 and
  7523 are whole, and radio codes are refused by every transmitter except
  Broadlink.
- The two files generated from their protocols (9344 Noblex and 9345 BGH) are
  consistent in every cell.
- The five files of the maintainer's own devices (climate 1832, 1390 and 1502;
  media player 1680 and 3074) have none of the defects above.

### 4.3 Recognising the remote

| Check | Result |
|---|---|
| Files found from two noisy signals of their own | 85 of 85 (44 climate, 25 media player, 9 fan, 7 light) |
| Air conditioners with at most 3 candidates | 29 of 44; 9 had more than 10, because many files share a protocol |
| Time of a search on a desktop computer | 1.3 s on average, 9.9 s at most |
| A second pass on 4,223 codes with mild, typical and harsh noise | 99.7 %, 99.3 % and 98.6 % read the same as the clean signal |
| Stored codes that it cannot read | `climate/3641` (all 601), 4 of `media_player/1123`, 1 each of 1360, 1620 and 3088 |

The search runs outside the event loop. On a small board it will take several
times longer, and it is not stopped if the dialog is closed (A-13).

### 4.4 RC5 and RC6

668 codes in 25 media player files are RC5 (494) or RC6 (174). Rewritten with
each value of the toggle, all of them keep their content, and one of the two
versions is always the stored one. No air conditioner code is taken for
RC5 or RC6.

## 5. Integration code

### 5.1 Findings

"New" means added in 3.0. "Inherited" means that 2.0.2 and the original
project behave the same.

| Id | Severity | Origin | Finding |
|---|---|---|---|
| A-1 | High | Inherited | **A send that fails is not reported.** (a) The services of Broadlink, Xiaomi, MQTT, ESPHome and ZHA are called without `blocking=True` (`controller.py:197`, `215`, `238`, `271`, `283`), so their errors never come back and the entity changes to "on". (b) LOOKin ignores the HTTP status (`controller.py:255`). (c) Every platform catches the error, logs it and returns normally (`climate.py:699`, `fan.py:296`, `media_player.py:318`, `light.py:323`), so the interface shows no error and an automation cannot tell. (d) `light.py:177` and `:301` set the state before sending: a light whose send fails shows "on". (e) No entity is ever unavailable, even when its emitter was deleted. |
| A-2 | Medium | New | **The check "this code cannot be sent by the chosen transmitter" lets 15 files through** for `Infrared` and ESPHome. `_can_send` (`config_flow.py:177`) converts the first code to the native format; when both are `Raw` the text is returned untouched and nothing is decoded. The 14 Xiaomi files and `fan/1175` are accepted and fail at every send. The trial shows the error; a user who skips it gets a device that never works. `yaml_import._all_can_be_sent` already does it right. |
| A-3 | Medium | New | **Editing a device whose file is missing ends in an error.** When a custom file is renamed, or a code is taken out of the library, the device fails to load (`__init__.py:26`), which is correct. But then "settings" raises `TypeError` (`config_flow.py:723`) and "emitter" raises from `next()` without a default (`config_flow.py:619`, `632`, `643`). Only "change the code" works. |
| A-4 | Medium | Inherited | **Two commands at the same time lose one.** `climate.py:371`, `408` and `424` read the other settings before taking the lock at `:477`. With the unit at 24 °C, setting 20 °C and a fan speed in parallel ends at 24 °C. Same pattern in `fan.py:168`. It needs a script with `parallel:` or two automations at once. |
| A-5 | Medium | Inherited | **Fan: while oscillating, a change of speed sends the oscillate code** instead of the speed (`fan.py:262`). On a remote where that key is a toggle it stops the swing, and the speed does not change. |
| A-6 | Low | New | **The trial always sends the same RC5/RC6 toggle.** Each press builds a new controller (`config_flow.py:678`), which starts at 0 (`controller.py:150`). On a Philips or Sky device with one key for on and off, the second press may be taken for a held key, and a good code looks broken. The toggle also starts at 0 after every restart. |
| A-7 | Low | New | **A captured signal with a zero timing ends the recognition step with an unknown error**: `ZeroDivisionError` in `recognize.py:217` and `philips.py:28`, not caught at `config_flow.py:505`. No other input made it fail in 150,000 tries. |
| A-8 | Low | New | **Pauses over 65.5 ms are shortened for every `Infrared` emitter** (`controller.py:331`), although only Tuya needs it. See section 3.2. The test of this (`tests/test_long_pauses.py`) only covers a final pause. |
| A-9 | Low | New | **Moving from YAML, three details.** The name of the entity is cleared before the entry exists (`config_flow.py:881` and `894`). A second YAML device with the same `unique_id` is dropped and still listed as moved (`yaml_import.py:34`). A device deleted from the interface comes back at the next start while it is still in YAML. |
| A-10 | Low | Inherited | **Climate and media player.** Changing the temperature while the unit is off sends the "off" code (`climate.py:392`). The 22 files with a separate "on" code send it before every change. The media player sets the source before sending it (`media_player.py:207`), and `source_names: {"X": "X"}` removes the source. |
| A-11 | Low | Inherited | The Broadlink repeat count is not carried over (section 3.2). |
| A-12 | Info | | The validator checks nothing in media player and light files, and only `speed` in fans (`device_data.py:437`). A custom file without `commands` raises `KeyError` instead of "invalid file". |
| A-13 | Info | | Performance: nothing blocks the event loop. The list of devices is read again at every trial menu, and each match of a recognition is loaded and validated one by one. |
| A-14 | Info | | Six modules import `voluptuous` and the manifest declares no requirement. It works because Home Assistant provides it; worth watching in future versions. |

### 5.2 What is sound

- **Life cycle of the entries**: setup, unload, reload when the options change
  or an entity is renamed, and a translated error when the code is missing.
  Entities are stored by their registry id, so renaming them breaks nothing.
- **No blocking I/O**: every file read, directory scan and search of the
  library goes through the executor.
- **Moving from YAML** can run at every start without making duplicates, and
  keeps `unique_id`, entity id, labels, last state and all eight YAML options.
- **The code number** is checked as ASCII digits before it is used: no path
  traversal. A missing file, invalid JSON and a radio code each give a proper
  message.
- **The options**: a minimum above the maximum is rejected, an empty list of
  modes is rejected, and limits outside the file are ignored by the entity.
- **Translations**: 281 keys in English and in Spanish, with the same
  placeholders; every key used by the code exists.
- **The fix of beta 3** holds: no signal that goes to a Tuya blaster has a
  timing over 65,535 µs.

## 6. Security

Threat model: the integration is installed by the administrator of a Home
Assistant. The device files are data from the community, received through pull
requests and through the sync with the original project. The tools are run by
a developer on their own computer.

### 6.1 Findings

| Id | Severity | Finding |
|---|---|---|
| S-1 | Medium | **A device file can hang Home Assistant.** `device_data.py:222` builds the list of temperatures with `while temp <= maxTemperature`. JSON accepts `1e308`, which passes the checks, and the loop never ends. `check_file` is awaited on the event loop (`smartir_entity.py:69`), so the whole system freezes, at every start, until the file is deleted. Reproduced. A file in the library would hang CI and be noticed; the realistic case is a file that a user copies into `custom_codes` from a forum. Fix: refuse values that are not finite, require minimum below maximum, limit the range, and run the check in the executor. |
| S-2 | Low | The manufacturer, the models and the names of the modes of a file are put into the text of the trial dialog without escaping (`config_flow.py:627`). A hostile file could show a link or load a remote image there. No script runs. |
| S-3 | Low | LOOKin: a `Raw` or `Pronto` code is put into the URL as it is (`controller.py:254`). A hostile file could request any path of the LOOKin device. The host is fixed by the administrator, so it cannot reach others. |
| S-4 | Low | There is no limit on the size of a code or the length of a timing. A hostile file can use much memory or time (26 MB and 0.85 s for a 400 kB Tuya code, on the event loop). The codes of the library are under 12 kB. |
| S-5 | Low | CI and releases: `hassfest@master` and `hacs/action@main` are moving references, and the other actions are tags; `pip install` is not pinned; the release workflow packs the zip without running the tests first; `master` is not protected; secret scanning and Dependabot are off. The third-party actions only run with read permission. |
| S-6 | Low | The two local web tools (`ir_code_finder_web.py`, `ac_generator_web.py`) listen only on 127.0.0.1, which is right, but do not check `Host` or `Origin`. A web page open at the same time could send them requests. |
| S-7 | Low | `library.py:75` accepts file names made of non-ASCII digits, and `int()` at `:88` then fails outside the `try`, which breaks the list of that type. |
| S-8 | Info | `tools/sync_upstream.py --apply` replaces by itself the files that were imported before when the original changes them; `git diff` is the only review. Its docstring says that files must pass a decode check, which only the report uses. |
| S-9 | Info | `pruebas/` and `README_UNIVERSAL.md` are kept out of git only by `.git/info/exclude`, which is local to one clone. `backups/` holds real Home Assistant registries behind one line of `.gitignore`. None was ever committed. |
| S-10 | Info | The commits of the fork carry a personal e-mail address, and `tests/test_interface.py` uses names of real rooms. A GitHub no-reply address avoids the first from now on. |

### 6.2 Checked and clean

- **Paths**: the code number is the only user input that reaches a path, and
  it is an integer. The integration writes no file; it only creates the
  `custom_codes/<type>` folders.
- **Code execution**: no `eval`, `exec`, `pickle`, `yaml.load`, `os.system` or
  `shell=True`. The only subprocess is `git log` with a list of arguments.
- **Network**: nothing is downloaded at run time. The only outgoing request is
  the one to the LOOKin device, to an IP set by the administrator, with a
  timeout.
- **What a device file controls**: only the content of the signal. The
  service, the entity, the MQTT topic, the ESPHome action and the host come
  from the configuration. `supportedController` is shown, never used to
  choose.
- **Secrets**: none in the tracked files or in the history of the fork. The
  documentation only uses example addresses. The screenshots show generic
  names.
- **The release zip** is built from a clean checkout, without local folders
  and without the `.invalid` files.
- **Workflows**: no `pull_request_target`, no expression of an event inside a
  `run:` block.
- **The shipped library** holds nothing that triggers any finding above.

## 7. Tests and CI

| | |
|---|---|
| Last run on `master` | 111 passed, on Python 3.14 and Home Assistant 2026.12.3 |
| Other checks | hassfest, the Marketplace action, the validator on every device file, CodeQL |
| When they run | Every push to `master`, every pull request, and once a week |
| CodeQL alerts | 18 open, none rated as security: 9 string concatenations in lists, 4 asserts with side effects in tests, 2 empty `except`, 1 comparison with `None`, and 2 "uninitialized variable" in `tools/convert_flipper.py:419` that are false (the line before exits). 4 path-injection alerts in `tools/ir_code_finder.py` are closed as fixed. |

Not covered by the tests:

- A send that fails, in any platform (A-1).
- The payload of Xiaomi, LOOKin, ESPHome, ZHA and generic MQTT.
- Fan direction and oscillation; brightness and colour temperature of lights;
  the fan, swing and preset setters of climate; Fahrenheit; the power sensor.
- Two commands at once (A-4).
- An entry that fails to load, and editing it (A-3).
- Empty signals: `tests/test_library_signals.py:28` skips them (D-2).
- A pause over 65.5 ms inside a signal (A-8).
- The minimum Home Assistant version.

Seven of the thirteen test modules are skipped when Home Assistant is not
installed, among them `test_recognize`, which does not need it.

## 8. Documentation

The numbers of the README and of `docs/CODES.md` are right (737 files, 273
brands, the origin of each group), the walkthrough of the interface matches
the code step by step, every command line of the tools is right, no link or
image is broken, and the changelog matches the tags from 2.0.0 to beta 6,
except for D-2. The licences stated for the sources were checked: Flipper-IRDB
is CC0 from commit `2319685`, `infrared-protocols` is MIT, and the 41
repositories of `docs/COMMUNITY_SOURCES.md` report MIT.

| Id | Severity | Finding |
|---|---|---|
| D-1 | High | **The pages of the default branch describe 3.0 to people who get 2.0.2.** The first YAML example of the four platform pages is `controller_type: Infrared`, which 2.0.2 rejects, and the README counts 737 files where 2.0.2 has 508. This solves itself the day 3.0.0 is the latest release; until then the 3.0-only parts need a label. |
| D-2 | Medium | **The changelog of beta 6 says that the tests check that no signal is empty. They do not** (`tests/test_library_signals.py:28`), and 14 are (L-4). `README.md:232` says that two codes of the library are damaged; `media_player/1380` LEFT is one byte short but converts, and the empty ones are not mentioned. |
| D-3 | Medium | **The `UFOR11` examples use a topic that Zigbee2MQTT does not listen to**: `home-assistant/office-ac/command` in the four platform pages. It must be `zigbee2mqtt/<name>/set`, which is also what the move to the emitter looks for. |
| D-4 | Medium | **There are no steps to go back to 2.0.2.** `README.md:175` says to keep the YAML in order to be able to, and nothing more. |
| D-5 | Medium | `README.md:143` describes the power sensor as "a sensor of the consumption". Only an on/off entity can be chosen (`config_flow.py:804`). |
| D-6 | Medium | "Limits of the conversion" does not mention the shortened pauses for every `Infrared` emitter or the fixed 38 kHz carrier (section 3.2). |
| D-7 | Medium | Texts of the original project that no longer apply: `docs/CODES_SYNTAX.md:5` ("do not create any issues… it will immediately closed"), `README.md:465` (a reference to a section that is gone), the bug report template (a label that does not exist, asks only for YAML) and `.github/stale.yml` (closes issues after 47 days, and does nothing without an app that is not installed). |
| D-8 | Low | `docs/CODES_SYNTAX.md`: `colorTemperature` is marked as mandatory and is not; `Infrared` is missing from the transmitters; the format of fan files is "TBD"; one JSON example is invalid. |
| D-9 | Low | The brand index corrects spellings (Dalkin, Ggeneral Electric…) that the interface still shows as they are in the files; nine files appear under another name there. |
| D-10 | Low | The 115 files from Flipper-IRDB have no record of the original file and commit, so "added after the CC0 date" cannot be checked from the repository. The 16 files that gained models are not listed either. |
| D-11 | Low | `test_device_data.py --docs` would append an old table to the generated ones. 19 `.invalid` files in `codes/climate` are explained nowhere. `docs/LIGHT.md:22` links to `homeassistant.io`. Several example codes do not exist. |
| D-12 | Low | Missing for a public project: `SECURITY.md`, `CONTRIBUTING.md` with the licence of contributed files, and an issue form for a wrong or missing code. The "experimental" notice is missing from the notes of beta 6. |

## 9. Recommendations

### 9.1 Before 3.0.0

Small changes, suggested for one more beta.

| # | What | Finding |
|---|---|---|
| 1 | Refuse temperatures that are not finite or out of a sane range, and build the list from a count | S-1 |
| 2 | Make the compatibility check decode the code for transmitters that need timings | A-2 |
| 3 | Editing a device whose file is missing: go to "change the code" with a message | A-3 |
| 4 | Report a failed send: `blocking=True`, check the LOOKin status, raise `HomeAssistantError` after logging, and in lights change the state after sending | A-1 |
| 5 | Keep the toggle between presses of the trial | A-6 |
| 6 | Treat any error while reading a captured signal as "could not be read" | A-7 |
| 7 | Set `temperatureUnit` to `F` in the nine files | L-1 |
| 8 | Take out `light/1040` and the six empty keys, make the test fail on empty signals, and correct the changelog line | L-4, D-2 |
| 9 | Documentation: the Zigbee2MQTT topic of the examples, the steps to go back to 2.0.2, the power sensor, the two limits of the conversion | D-3 to D-6 |

On the day of the release: take the "experimental" notice out of the README,
and D-1 solves itself.

Item 4 changes behaviour that comes from the original project, so it deserves
a few days of use before the release. With Zigbee2MQTT the blaster answers
after the message is published, so a signal that it rejects will still not be
seen by Home Assistant; that case can only be found in the Zigbee2MQTT log.

### 9.2 Soon after

- Take the dry and fan modes out of `climate/1105`, or mark the file (L-2).
- Review the 424 signals of the appendix with the vote-per-bit method, as was
  done for beta 6 (L-3).
- Read the other settings inside the lock (A-4) and fix the oscillation branch
  of fans (A-5).
- Limit the shortening of pauses to the emitters that need it, and test a
  pause inside a signal (A-8).
- The three details of the move from YAML (A-9).
- Limits on the size of a code, escaping in the trial dialog and in the
  LOOKin URL (S-2 to S-4).
- Pin the actions to commits, run the tests before packing a release, protect
  `master`, turn on secret scanning (S-5).
- Tests for the cases of section 7, and one job on Home Assistant 2026.11.0.

### 9.3 Later

- Carry the repeat count of Broadlink packets (A-11).
- Validate media player, light and fan files (A-12, S-7).
- Rewrite the texts inherited from the original project, add `SECURITY.md` and
  `CONTRIBUTING.md`, record the origin of the Flipper files (D-7 to D-12).
- Trim the ranges that are wider than the units take (L-5).

## Appendix A. Signals filed under the wrong temperature

These lists come from a statistical comparison, not from knowing each
protocol. A few entries may be the way the remote really behaves.

<details>
<summary>The same signal for two temperatures that are not at the end of the range (224 signals, 27 files)</summary>

| File | Brand | Signals | Example: column and temperatures that share a signal |
|---|---|---|---|
| 1389 | Midea | 81 | `cool / low`: 64, 65 |
| 2780 | Xiaomi | 49 | `cool / level1`: 21, 31 |
| 1501 | Sanyo | 23 | `heat / auto`: 23 to 27 |
| 1105 | Daikin | 13 | `dry / auto`: 66, 85 |
| 1115 | Daikin | 5 | `auto / auto / stop_swing`: 30, 31 |
| 1693 | Mitsubishi Heavy | 5 | `dry / auto`: 24, 25 |
| 5127 | Daikin | 5 | `dry / auto / static`: 27, 28 |
| 1163 | Carrier | 4 | `heat_cool / auto`: 83, 86 |
| 1360 | Springer | 4 | `cool / low`: 21, 22 |
| 1500 | Sanyo | 4 | `cool / low`: 26, 27 |
| 2840 | HTW | 4 | `auto / low`: 21, 22 |
| 3080 | Voltas | 4 | `cool / auto / Swing Off`: 25 to 29 |
| 9337 | Samsung | 4 | `heat / quiet / off`: 28, 29 |
| 1188 | Gree | 2 | `cool / high`: 74, 75 |
| 1409 | Samsung | 2 | `dry / auto`: 16, 18 |
| 1413 | Samsung | 2 | `heat / quiet / off`: 28, 29 |
| 1690 | Mitsubishi Heavy | 2 | `cool / auto`: 18, 20 |
| 1900 | TCL | 2 | `heat / auto`: 21, 22 |
| 1085 | Hitachi | 1 | `cool / high`: 19, 20 |
| 1266 | Toshiba | 1 | `heat_cool / boost / medium_low`: 27, 28 |
| 1285 | Fujitsu | 1 | `cool / med`: 20, 21 |
| 1400 | Samsung | 1 | `heat / quiet`: 28, 29 |
| 1684 | Mitsubishi Heavy Industries | 1 | `cool / high`: 27, 28 |
| 1692 | Mitsubishi Heavy | 1 | `dry / auto`: 25, 26 |
| 2041 | Pioneer | 1 | `heat_cool / level5`: 67, 68 |
| 2120 | Technibel | 1 | `dry / auto`: 13, 14 |
| 7285 | Fujitsu | 1 | `cool / med`: 20, 21 |

</details>

<details>
<summary>The temperature bits of another temperature (232 signals, 41 files)</summary>

| File | Brand | Signals | Example: cell → temperature whose bits it carries |
|---|---|---|---|
| 9337 | Samsung | 36 | `heat / quiet / off / 29` → 28 or 30 |
| 2041 | Pioneer | 18 | `cool / auto / 63` → 62 or 61 |
| 1961 | AUX | 17 | `cool / silence / 23.5` → 24 |
| 1413 | Samsung | 16 | `heat / quiet / off / 29` → 28 or 30 |
| 1404 | Samsung | 16 | `cool / Eco / swing / 16` → 24, 25 or 26 |
| 8215 | Fujitsu | 15 | `cool / auto / static / 17` → 16, 18 or 20 |
| 1408 | Samsung | 13 | `heat / low / swing / 30` → 29 |
| 1411 | Samsung | 10 | `dry / low / swing / 17` → 16 or 18 |
| 1400 | Samsung | 8 | `heat / quiet / 29` → 28 or 30 |
| 1290 | Fujitsu | 6 | `heat / auto / 17` → 19 |
| 5127 | Daikin | 5 | `dry / auto / static / 28` → 27 |
| 2020 | Ariston | 5 | `cool / auto / 17` → 18 |
| 1693 | Mitsubishi Heavy | 5 | `dry / auto / 24` → 25 |
| 1409 | Samsung | 5 | `dry / auto / 17` → 16 or 18 |
| 9338 | Samsung | 4 | `dry / low / 17` → 16 or 18 |
| 3080 | Voltas | 4 | `cool / auto / Swing Off / 25` → 29 |
| 2840 | HTW | 4 | `auto / low / 22` → 21 |
| 1581 | Chigo | 4 | `heat_cool / auto / 23` → 24, 25 or 26 |
| 1360 | Springer | 4 | `cool / low / 21` → 22 |
| 1163 | Carrier | 4 | `heat_cool / auto / 86` → 83 |
| 2520 | Galanz | 3 | `cool / high / 20` → 16, 17 or 18 |
| 1407 | Samsung | 3 | `cool / med / stop / 16` → 17 |
| 8720 | Viomi | 2 | `cool / auto / 18` → 16 or 24 |
| 2120 | Technibel | 2 | `cool / mid / 10` → 11 |
| 1690 | Mitsubishi Heavy | 2 | `cool / auto / 20` → 18 |
| 1389 | Midea | 2 | `cool / low / 73` → 74 or 75 |
| 1266 | Toshiba | 2 | `auto / eco / auto / 17` → 30 |
| 1188 | Gree | 2 | `cool / high / 75` → 74 |
| 1182 | Gree | 2 | `dry / low / 16` → 30 |
| 1086 | Hitachi | 2 | `cool / mid / 16` → 17, 18 or 19 |
| 7285 | Fujitsu | 1 | `cool / med / 21` → 20 |
| 2700 | Kolin | 1 | `cool / high / auto / 31` → 30 |
| 2663 | Hyundai | 1 | `heat_cool / low / 16` → 17 |
| 2140 | Unionaire | 1 | `cool / auto / 20` → 21 |
| 1692 | Mitsubishi Heavy | 1 | `dry / auto / 25` → 26 |
| 1691 | Mitsubishi Heavy | 1 | `dry / medium / center / 18` → 19 |
| 1684 | Mitsubishi Heavy Industries | 1 | `cool / high / 28` → 27 |
| 1501 | Sanyo | 1 | `heat / med / 19` → 16, 17 or 18 |
| 1285 | Fujitsu | 1 | `cool / med / 21` → 20 |
| 1220 | Sungold | 1 | `cool / auto / 86` → 85 |
| 1126 | Mitsubishi Electric | 1 | `fan_only / mid / 22` → 21 |

</details>

## Appendix B. Files with a range wider than the unit takes

1108, 1115, 1122, 1182, 1220, 1282, 1285, 1290, 1295, 1389, 1400, 1404, 1407,
1408, 1409, 1411, 1413, 1500, 1501, 1581, 1627, 1684, 1691, 1961, 1964, 2020,
2041, 2060, 2140, 2242, 2244, 2520, 2640, 2663, 2700, 3101, 3660, 5123, 5126,
7285, 7286, 8215, 9336, 9337 and 9338 (1,284 signals; L-5).

## Appendix C. Files with irregular signals

Files with four or more (L-7); 42 other files have one to three.

| File | Brand | Signals in the tables | Irregular |
|---|---|---|---|
| 1105 | Daikin | 1,033 | 416 |
| 3080 | Voltas | 716 | 79 |
| 1137 | Mitsubishi Electric | 2,240 | 68 |
| 8200 | Mitsubishi Electric | 2,240 | 68 |
| 7260 | Toshiba | 447 | 44 |
| 1139 | Mitsubishi | 56 | 35 |
| 5124 | Daikin | 1,584 | 35 |
| 1143 | Mitsubishi Electric | 756 | 29 |
| 3680 | Kaysun | 420 | 28 |
| 1397 | Midea | 400 | 9 |
| 1191 | Gree | 450 | 8 |
| 1136 | Mitsubishi Electric | 1,728 | 6 |
| 1409 | Samsung | 375 | 6 |
