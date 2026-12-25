#!/usr/bin/env python3
"""Convert a Flipper Zero remote (.ir) into a SmartIR device file.

Reads the buttons that the Flipper stores by protocol (NEC, Samsung, RC5, RC6,
Sony SIRC, Kaseikyo, Pioneer, RCA) and the ones it stores as raw timings, and
writes a media player or a light with the names that SmartIR uses. The buttons
without an equivalent become sources of the media player.

Air conditioners are out of reach: they need the code of every combination of
mode, fan speed and temperature (see ac_generator.py). So are fans whose remote
only has "next speed" buttons.

Usage:
    python3 tools/convert_flipper.py Remote.ir 9100.json \\
        --manufacturer Sony --model "RM-ED011 (remote)"
    python3 tools/convert_flipper.py Lamp.ir 9100.json --type light \\
        --manufacturer Acme --model "Desk lamp" --to Tuya
"""

import argparse
import json
import os
import re
import sys

sys.path.insert(
    0, os.path.join(os.path.dirname(__file__), "..", "custom_components", "smartir")
)
import code_converter as cc  # noqa: E402

CONTROLLERS = {
    cc.ENC_BASE64: "Broadlink",
    cc.ENC_RAW: "ESPHome",
    cc.ENC_TUYA: "MQTT",
}

# --- signals -----------------------------------------------------------------
#
# Timings and bit order of the Flipper firmware (lib/infrared/encoder_decoder),
# always sending the least significant bit first.


def _bits(*fields):
    """Bits of (value, length) fields, least significant first."""
    return [value >> i & 1 for value, length in fields for i in range(length)]


def _distance(header, mark, zero, one, bits):
    """A bit is told by the length of the space after its mark."""
    pulses = list(header)
    for bit in bits:
        pulses += [mark, one if bit else zero]
    return [*pulses, mark]


def _framed(frame, period, times):
    """Repeat a frame, starting one every period."""
    gap = period - sum(frame)
    return ([*frame, gap] * times)[:-1]


def _nec(bits):
    return _distance((9000, 4500), 560, 560, 1690, bits)


def _sirc(address, command, address_bits):
    pulses = [2400, 600]
    for bit in _bits((command, 7), (address, address_bits)):
        pulses += [1200 if bit else 600, 600]
    # Sony devices only obey a frame that arrives three times.
    return _framed(pulses[:-1], 45000, 3)


def _kaseikyo(address, command):
    vendor = address >> 8 & 0xFFFF
    parity = (vendor & 0xFF) ^ (vendor >> 8)
    parity = (parity & 0xF) ^ (parity >> 4)
    third = parity | (address >> 4 & 0xF) << 4
    fourth = (address & 0xF) | (command & 0xF) << 4
    fifth = (address >> 24 & 3) << 6 | command >> 4 & 0x3F
    check = third ^ fourth ^ fifth
    bits = _bits((vendor, 16), (third, 8), (fourth, 8), (fifth, 8), (check, 8))
    return _distance((3456, 1728), 432, 432, 1296, bits)


def _joined(levels):
    """Merge (level, duration) steps, from the first mark to the last one."""
    merged = []
    for level, duration in levels:
        if merged and merged[-1][0] == level:
            merged[-1][1] += duration
        elif merged or level:
            merged.append([level, duration])
    if not merged[-1][0]:
        merged.pop()
    return [duration for _, duration in merged]


def _msb(value, length):
    return [value >> i & 1 for i in reversed(range(length))]


def _rc5(address, command, extended):
    # The second start bit doubles as the inverted seventh bit of the command.
    bits = [1, 0 if extended else 1, 0, *_msb(address, 5), *_msb(command, 6)]
    return _joined((level, 888) for bit in bits for level in (1 - bit, bit))


def _rc6(address, command):
    levels = [(1, 2666), (0, 889)]
    bits = [1, 0, 0, 0, 0, *_msb(address, 8), *_msb(command, 8)]
    for i, bit in enumerate(bits):
        length = 888 if i == 4 else 444  # the toggle lasts twice as long
        levels += [(bit, length), (1 - bit, length)]
    return _joined(levels)


_PROTOCOLS = {
    "NEC": lambda a, c: _nec(_bits((a, 8), (~a, 8), (c, 8), (~c, 8))),
    "NECext": lambda a, c: _nec(_bits((a, 16), (c, 16))),
    "NEC42": lambda a, c: _nec(_bits((a, 13), (~a, 13), (c, 8), (~c, 8))),
    "NEC42ext": lambda a, c: _nec(_bits((a, 26), (c, 16))),
    "Samsung32": lambda a, c: _distance(
        (4500, 4500), 550, 550, 1650, _bits((a, 8), (a, 8), (c, 8), (~c, 8))
    ),
    "RC5": lambda a, c: _rc5(a, c, False),
    "RC5X": lambda a, c: _rc5(a, c, True),
    "RC6": _rc6,
    "SIRC": lambda a, c: _sirc(a, c, 5),
    "SIRC15": lambda a, c: _sirc(a, c, 8),
    "SIRC20": lambda a, c: _sirc(a, c, 13),
    "Kaseikyo": _kaseikyo,
    "RCA": lambda a, c: _distance(
        (4000, 4000), 500, 1000, 2000, _bits((a, 4), (c, 8), (~a, 4), (~c, 8))
    ),
}


def _pioneer(address, command):
    bits = _bits((address, 8), (~address, 8), (command, 8), (~command, 8), (0, 1))
    frame = _distance((8500, 4225), 500, 500, 1500, bits)
    return [*frame, 26000, *frame]


_PROTOCOLS["Pioneer"] = _pioneer


_LONGEST_SPACE = 200000
_FRAMES = 4


def _alike(one, other):
    return len(one) == len(other) and all(
        abs(a - b) <= 0.25 * max(a, b) + 100 for a, b in zip(one, other, strict=True)
    )


def _short(pulses):
    """Leave four frames of a button that was held down while capturing.

    Some remotes alternate two frames, so each is compared with the one before
    the previous one. The first may be different from the rest.
    """
    frames, start = [], 0
    for i in range(1, len(pulses), 2):
        if pulses[i] > 8000:
            frames.append(pulses[start:i])
            start = i + 1
    if len(frames) <= _FRAMES or not all(
        _alike(frames[i], frames[i - 2]) for i in range(3, len(frames))
    ):
        return pulses
    return pulses[: sum(len(frame) + 1 for frame in frames[:_FRAMES]) - 1]


def _number(text):
    """Four hexadecimal bytes, the lowest first."""
    return int.from_bytes(bytes.fromhex(text), "little")


def button_pulses(button, repeats=0):
    """Return the timings of a button, or raise ValueError.

    With repeats, the NEC ones carry that many of the short frames that the
    remote sends while the button is held.
    """
    if button.get("type") == "raw":
        frequency = int(button.get("frequency", 38000))
        if not 30000 <= frequency <= 60000:
            raise ValueError(f"its carrier is {frequency} Hz")
        pulses = [int(value) for value in button.get("data", "").split()]
        if len(pulses) < 6 or min(pulses) <= 0:
            raise ValueError("its raw signal is empty or damaged")
        # What comes after such a silence is another press of the button.
        for i in range(1, len(pulses), 2):
            if pulses[i] > _LONGEST_SPACE:
                pulses = pulses[:i]
                break
        return _short(pulses if len(pulses) % 2 else pulses[:-1])
    protocol = button.get("protocol")
    if protocol not in _PROTOCOLS:
        raise ValueError(f"unknown protocol {protocol}")
    try:
        address, command = _number(button["address"]), _number(button["command"])
    except (KeyError, ValueError):
        raise ValueError("its address or command is damaged") from None
    pulses = _PROTOCOLS[protocol](address, command)
    if protocol.startswith("NEC"):
        gap = 110000 - sum(pulses)
        for _ in range(repeats):
            pulses += [gap, 9000, 2250, 560]
            gap = 110000 - 9000 - 2250 - 560
    return pulses


def read_buttons(text):
    """Return the buttons of a .ir file, in order."""
    if not re.search(r"^\ufeff?Filetype:", text, re.MULTILINE):
        raise ValueError("this is not a Flipper infrared file")
    buttons = []
    for line in text.splitlines():
        key, colon, value = line.partition(":")
        key, value = key.strip(), value.strip()
        if not colon or key.startswith("#"):
            continue
        if key == "name":
            buttons.append({"name": value})
        elif buttons:
            buttons[-1][key] = value
    return buttons


# --- names -------------------------------------------------------------------

_POWER = {"power", "pwr", "onoff", "poweronoff", "powertoggle", "standby"}
_ON = {"poweron", "on"}
_OFF = {"poweroff", "off"}
_MEDIA = {
    "volumeUp": {
        "volup",
        "vol+",
        "volumeup",
        "volume+",
        "+volume",
        "vup",
        "volumeplus",
    },
    "volumeDown": {
        *("voldn", "voldown", "vol-", "volumedown", "volumedn", "volume-"),
        *("-volume", "vdown", "vdn", "volumeminus"),
    },
    "mute": {"mute", "muting"},
    "nextChannel": {"chnext", "chup", "ch+", "channelup", "channel+", "channext"},
    "previousChannel": {
        *("chprev", "chdn", "chdown", "ch-", "channeldn", "channeldown"),
        *("channel-", "chanprev"),
    },
}
# In a player without channels SmartIR moves between tracks with them.
_TRACKS = {
    "nextChannel": {"next", "skipforward", "nexttrack"},
    "previousChannel": {"prev", "previous", "skipback", "prevtrack"},
}
_LIGHT = {
    "brighten": {"brightnessup", "brightness+", "b+"},
    "dim": {"brightnessdn", "brightnessdown", "brightness-", "b-", "dim"},
    "night": {"nightlight", "night"},
}
_WHITE = re.compile(r"(\d{4})k")  # 3000K
_CAPITALS = set(
    "am apa av bt cc cd dab dbb diy dsc dts dvd dvi epg eq fm hdmi led mp3 mts "
    "ok pc pip rca rgb tv txt usb uv vcr vga".split()
)
# Steps of brightness of the lights: the remotes don't tell how many there are.
_BRIGHTNESS = [26, 51, 77, 102, 128, 153, 179, 204, 230, 255]


def _key(name):
    return re.sub(r"[\s_./]", "", name.lower())


def _label(name):
    """A readable name for a button: hdmi_1 becomes HDMI 1."""
    digit = re.fullmatch(r"(?:num|digit)?[\s_]*(\d)", name.lower())
    if digit:
        return f"Channel {digit[1]}"  # as SmartIR looks up the digits
    words = []
    for word in re.split(r"[\s_]+", name.strip("_ ")):
        if re.sub(r"\d+$", "", word.lower()) in _CAPITALS:
            word = word.upper()
        elif word.islower():
            word = word[0].upper() + word[1:]
        words.append(word)
    return " ".join(words)


def _assign(signals, commands, names):
    """Move to the commands the signals with those names."""
    for command, spellings in names.items():
        for name in signals:
            if command not in commands and _key(name) in spellings:
                commands[command] = signals.pop(name)
                break


def convert(buttons, kind, encoding=cc.ENC_BASE64, repeats=0):
    """Return (commands, warnings) of the buttons of a remote."""
    signals, warnings = {}, []
    for button in buttons:
        name = button["name"]
        try:
            code = cc.encode_from_pulses(button_pulses(button, repeats), encoding)
        except ValueError as error:
            warnings.append(f"'{name}' left out: {error}")
            continue
        if name in signals:
            if signals[name] == code:
                continue
            count = 2
            while f"{name} {count}" in signals:
                count += 1
            name = f"{name} {count}"
        signals[name] = code

    commands = {}
    _assign(signals, commands, {"on": _ON, "off": _OFF})
    if "on" not in commands or "off" not in commands:
        # The same button does both, or the one that is missing.
        power = [name for name in signals if _key(name) in _POWER]
        power += [name for name in signals if "power" in name.lower().split("_")]
        if power:
            code = signals.pop(power[0])
            commands.setdefault("on", code)
            commands.setdefault("off", code)
    if "off" not in commands:
        warnings.append("there is no button to turn it off")

    if kind == "light":
        _assign(signals, commands, _LIGHT)
        if ("brighten" in commands) != ("dim" in commands):
            warnings.append("the brightness needs a button to raise and one to lower")
            for command in ("brighten", "dim"):
                if command in commands:
                    signals[f"brightness {command}"] = commands.pop(command)
        whites = {name: _WHITE.fullmatch(_key(name)) for name in signals}
        whites = {match[1]: name for name, match in whites.items() if match}
        if len(whites) > 1:
            commands["colorTemperature"] = {
                kelvin: signals.pop(whites[kelvin]) for kelvin in sorted(whites)
            }
        for name, code in signals.items():
            commands.setdefault(_label(name), code)
        return commands, warnings

    _assign(signals, commands, _MEDIA)
    if "nextChannel" not in commands and "previousChannel" not in commands:
        _assign(signals, commands, _TRACKS)
    sources = {}
    for name, code in signals.items():
        label, count = _label(name), 2
        while label in sources:
            label, count = f"{_label(name)} {count}", count + 1
        sources[label] = code
    if sources:
        commands["sources"] = sources
    return commands, warnings


def device(text, kind, manufacturer, models, encoding=cc.ENC_BASE64, repeats=0):
    """Return (device data, warnings) of the contents of a .ir file."""
    commands, warnings = convert(read_buttons(text), kind, encoding, repeats)
    data = {
        "manufacturer": manufacturer,
        "supportedModels": models,
        "supportedController": CONTROLLERS[encoding],
        "commandsEncoding": encoding,
    }
    if kind == "light":
        steps = "brighten" in commands and "dim" in commands
        data["brightness"] = _BRIGHTNESS if steps else []
        whites = commands.get("colorTemperature", {})
        data["colorTemperature"] = [int(kelvin) for kelvin in whites]
    data["commands"] = commands
    return data, warnings


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("input", help="the .ir file")
    parser.add_argument("output", help="the device file to create")
    parser.add_argument("--manufacturer", required=True)
    parser.add_argument("--model", required=True, action="append", dest="models")
    parser.add_argument(
        "--type", default="media_player", choices=("media_player", "light")
    )
    parser.add_argument("--to", default=cc.ENC_BASE64, choices=list(CONTROLLERS))
    parser.add_argument(
        "--repeats",
        type=int,
        default=0,
        help="NEC repeat frames after each code, for devices that demand them",
    )
    args = parser.parse_args()

    try:
        with open(args.input, encoding="utf-8", errors="replace") as file:
            data, warnings = device(
                file.read(),
                args.type,
                args.manufacturer,
                args.models,
                args.to,
                args.repeats,
            )
    except (OSError, ValueError) as error:
        parser.error(str(error))
    for warning in warnings:
        print(f"Warning: {warning}")
    if not data["commands"]:
        parser.error("the file has no usable buttons")
    try:
        with open(args.output, "x", encoding="utf-8") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)
            file.write("\n")
    except FileExistsError:
        parser.error(f"{args.output} already exists")
    commands = data["commands"]
    print(f"{args.output}: {', '.join(c for c in commands if c != 'sources')}")
    if sources := commands.get("sources"):
        print(f"Sources: {', '.join(sources)}")


if __name__ == "__main__":
    main()
