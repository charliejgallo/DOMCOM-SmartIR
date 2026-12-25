#!/usr/bin/env python3
"""Write the tables of the device files in docs, from the files themselves.

    python3 tools/build_code_tables.py           # writes them
    python3 tools/build_code_tables.py --check   # only says if they are out of date

It writes docs/CODES.md (summary, protocols and index by brand) and the tables
of the four docs/*_CODES.md. The protocol is recognised by the shape of the
signals: the header, how many bits there are and the first bytes, which are the
same in every signal of an air conditioner.
"""

import argparse
import base64
import collections
import importlib
import json
import os
import re
import sys
import types

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

# The integration as a package, without running its __init__, which needs
# Home Assistant.
package = types.ModuleType("smartir_files")
package.__path__ = [os.path.join(ROOT, "custom_components", "smartir")]
sys.modules["smartir_files"] = package
cc = importlib.import_module("smartir_files.code_converter")
philips = importlib.import_module("smartir_files.philips")

MARK = "<!-- Written by tools/build_code_tables.py: do not edit the table by hand. -->"
KINDS = {
    "climate": ("Air conditioners", "CLIMATE_CODES.md"),
    "media_player": ("TVs, audio and video", "MEDIA_PLAYER_CODES.md"),
    "fan": ("Fans", "FAN_CODES.md"),
    "light": ("Lights", "LIGHT_CODES.md"),
}
# How many signals of each file are read to recognise the protocol.
SAMPLE = 9
UNKNOWN = "Not identified"
RADIO = "Radio"
XIAOMI = "Xiaomi's own format"
# Brands that some files write in another way. The files keep it, because the
# sync with the original projects compares it.
BRANDS = {
    "Dalkin": "Daikin",
    "FUJITSU": "Fujitsu",
    "Ggeneral Electric": "General Electric",
    "Grunding": "Grundig",
    "Hyndai": "Hyundai",
    "SHARP": "Sharp",
    "Senville (F-native, RG66A2/BGEFU1)": "Senville",
}

# First bytes (as each remote sends them, the lowest bit first), bits of the
# first frames, protocol. A None matches anything.
AIR_CONDITIONERS = [
    ("11 DA 27", None, "Daikin"),
    ("11 DA 17", None, "Daikin"),
    ("16", (64,), "Daikin 64"),
    ("23 CB 26 02", (112,), "TCL 112"),
    ("23 CB 26 01", (112,), "TCL 112 / Mitsubishi 112"),
    ("23 CB 26 21", (136,), "Mitsubishi Electric 136"),
    ("23 CB 26 01", (144,), "Mitsubishi Electric"),
    ("23 CB 26 01", (40, 144), "Mitsubishi Electric"),
    ("52 AE C3 1A", (152,), "Mitsubishi Heavy 152"),
    ("52 AE C3 26", (88,), "Mitsubishi Heavy 88"),
    ("02 20 E0 04", (64,), "Panasonic"),
    ("14 63 00 10", None, "Fujitsu"),
    ("83 06", (48, 64), "Whirlpool / Hisense"),
    ("4F B0", (72,), "Toshiba"),
    ("4F B0", (80,), "Toshiba"),
    ("02 92", (56,), "Samsung"),
    ("02 B2", (56,), "Samsung"),
    ("AA 5A CF", (104,), "Sharp"),
    ("01 10 30 40", None, "Hitachi"),
    ("01 10 00 40", None, "Hitachi"),
    ("40 00 14 80", (152,), "Sanyo 152"),
    ("6A 71", (72,), "Sanyo 72"),
    ("65", (112,), "Haier"),
    ("65", (176,), "Haier 176"),
    ("C3", (104,), "Electra / AUX"),
    ("11", (28,), "LG"),
    ("4D B2", (48,), "Coolix"),
    ("D3 11", (56,), "Airton"),
]
ABOUT = {
    "Airton": "56 bits",
    "Coolix": "24 bits, each byte followed by its opposite, usually sent twice",
    "Daikin": "Two or three frames; the first bytes are `11 DA`",
    "Daikin 64": "64 bits",
    "Electra / AUX": "104 bits; starts with `C3`",
    "Fujitsu": "Starts with `14 63`; 120, 128 or 144 bits",
    "Gree": "35 + 32 bits, once or twice",
    "Haier": "112 bits",
    "Haier 176": "176 bits",
    "Hitachi": "Starts with `01 10`; from 224 to 344 bits",
    "JVC": "16 bits",
    "Kaseikyo": "48 bits or more; used by Panasonic and Denon",
    "LG": "28 bits",
    "Midea": "48 bits, usually sent again with the opposite bits",
    "Mitsubishi Electric": "144 bits; starts with `23 CB 26`",
    "Mitsubishi Electric 136": "136 bits; starts with `23 CB 26`",
    "Mitsubishi Heavy 88": "88 bits; starts with `52 AE C3`",
    "Mitsubishi Heavy 152": "152 bits; starts with `52 AE C3`",
    "NEC": "32 bits; the most common in remotes of every kind",
    "Panasonic": "64 + 152 bits; starts with `02 20 E0 04`",
    "Pioneer": "32 bits, like NEC with another carrier and repeated",
    RADIO: "Radio, not infrared: only for the Broadlink models that send it",
    "RC5": "Philips, 14 bits; one of them alternates with each press",
    "RC6": "Philips, 20 bits or more; one of them alternates with each press",
    "RCA": "24 bits",
    "Samsung": "Frames of 56 bits; starts with `02 92` or `02 B2`",
    "Samsung 32": "32 bits, with the address sent twice",
    "Sanyo 72": "72 bits",
    "Sanyo 152": "152 bits",
    "Sharp": "104 bits; starts with `AA 5A CF`",
    "Sony": "12, 15 or 20 bits",
    "Symphony": "12 bits, repeated",
    "TCL 112": "112 bits, in two different messages",
    "TCL 112 / Mitsubishi 112": "112 bits; starts with `23 CB 26 01`",
    "Toshiba": "72 or 80 bits, sent twice; starts with `4F B0`",
    XIAOMI: "Compressed: only for a Xiaomi transmitter",
    "Whirlpool / Hisense": "48 + 64 + 56 bits; starts with `83 06`",
}


def frames(pulses):
    """Return the header and the bits that the spaces of each frame carry."""
    spaces = sorted(space for space in pulses[3::2] if space < 3000)
    if len(spaces) < 6:
        return None, []
    short, long = spaces[len(spaces) // 20], spaces[-len(spaces) // 20 - 1]
    limit = (short + long) / 2
    header, found, bits = None, [], ""
    for index in range(0, len(pulses), 2):
        mark = pulses[index]
        space = pulses[index + 1] if index + 1 < len(pulses) else 99999
        leader = mark > 2200 or (2.3 * long < space < 12000 and not bits)
        if leader or space > 2.3 * long:
            if bits:
                found.append(bits)
            bits = ""
            if leader and header is None:
                header = (mark, space)
        else:
            bits += "1" if space > limit else "0"
    if bits:
        found.append(bits)
    return header, [bits for bits in found if len(bits) > 6]


def octets(bits):
    """Return the whole bytes of a frame, the lowest bit first."""
    return [int(bits[i : i + 8][::-1], 2) for i in range(0, len(bits) - 7, 8)]


def near(header, mark, space):
    """Whether a header is about the expected one."""
    return header is not None and all(
        abs(real - wanted) < wanted * 0.13
        for real, wanted in zip(header, (mark, space))  # noqa: B905
    )


def by_changes(pulses):
    """Recognise the protocols of Philips and Sony, which do not use the spaces."""
    if found := philips.contents(pulses):
        return found[0].upper()
    marks = pulses[2:24:2]
    if 2100 < pulses[0] < 2700 and marks and all(400 < mark < 1500 for mark in marks):
        spaces = [space for space in pulses[1:23:2] if space < 5000]
        if spaces and max(spaces) < 900 and max(marks) > 950:
            return "Sony"
    return None


def protocol(pulses, kind):
    """Return the name of the protocol of a signal, or the bits it has."""
    if len(pulses) < 12:
        return UNKNOWN
    if kind != "climate" and (name := by_changes(pulses)):
        return name
    header, found = frames(pulses)
    if not found:
        return UNKNOWN
    sizes = tuple(len(bits) for bits in found)
    first = octets(found[0])
    text = " ".join(f"{octet:02X}" for octet in first)
    if kind == "climate":
        if sizes[0] == 35 and found[0].endswith("1010010"):
            return "Gree"
        if sizes[0] == 35 and len(first) == 4 and first[3] >> 4 == 5:
            return "Gree"
        if sizes[0] in (56, 57) and near(header, 3000, 9000):
            return "Samsung"
        for start, wanted, name in AIR_CONDITIONERS:
            for bits in found[:2]:
                same = " ".join(f"{octet:02X}" for octet in octets(bits)).startswith(
                    start
                )
                if same and (wanted is None or sizes[: len(wanted)] == wanted):
                    return name
        if sizes[0] == 48 and near(header, 4400, 4400):
            if first[0] & 0x0F == 5:
                return "Midea"
            if all(first[i] ^ first[i + 1] == 255 for i in (0, 2, 4)):
                return "Coolix"
    else:
        if sizes[0] in (31, 32) and near(header, 9000, 4500):
            if first[0] >> 4 == 0xA and near(header, 8500, 4225) and header[1] < 4350:
                return "Pioneer"
            return "NEC"
        if sizes[0] == 32 and near(header, 4500, 4500) and first[0] == first[1]:
            return "Samsung 32"
        if sizes[0] == 24 and near(header, 3900, 3900):
            return "RCA"
        if sizes[0] == 16 and near(header, 8400, 4200):
            return "JVC"
        if (
            sizes[0] >= 48
            and text.startswith(("02 20", "54 32", "23 CB"))
            and near(header, 3450, 1730)
        ):
            return "Kaseikyo"
        if sizes[0] in (10, 11, 12) and header is None:
            # Every bit lasts the same: only the share of light changes.
            bits = [sum(pulses[i : i + 2]) for i in range(0, 20, 2)]
            if all(1400 < bit < 1900 for bit in bits):
                return "Symphony"
    total = " + ".join(str(size) for size in sizes[:3])
    return f"{UNKNOWN} ({total} bits)"


def signals(node):
    """Yield the codes of a device file."""
    if isinstance(node, dict):
        for value in node.values():
            yield from signals(value)
    elif isinstance(node, list):
        if node:
            yield from signals(node[0])
    elif node:
        yield node


def is_radio(code):
    """Whether a Broadlink code is of 433 or 315 MHz."""
    return base64.b64decode(code[:4])[0] in (0x78, 0x79, 0xB1, 0xB2, 0xD7)


def recognise(data, kind):
    """Return the protocol that most of the signals of a file have."""
    codes = list(signals(data["commands"]))
    votes = collections.Counter()
    for code in codes[:: max(1, len(codes) // SAMPLE)]:
        if isinstance(code, str) and code.startswith("{"):
            votes[json.loads(code).get("Protocol", UNKNOWN)] += 1
            continue
        if data["commandsEncoding"] == "Base64" and is_radio(code):
            votes[RADIO] += 1
            continue
        try:
            pulses = cc.decode_to_pulses(code, data["commandsEncoding"])
        except Exception:  # noqa: BLE001 - a damaged or proprietary code
            continue
        votes[protocol([abs(int(pulse)) for pulse in pulses], kind)] += 1
    if not votes:
        return XIAOMI if data["supportedController"] == "Xiaomi" else UNKNOWN
    # What is known weighs more than a badly read signal.
    if votes[RADIO]:
        return RADIO
    known = [(n, name) for name, n in votes.items() if not name.startswith(UNKNOWN)]
    if known and max(known)[0] * 3 >= sum(votes.values()):
        return max(known)[1]
    return votes.most_common(1)[0][0]


def number(value):
    """Write a temperature without useless decimals."""
    return f"{float(value):g}"


MODE_NAMES = {
    "cool": "cool",
    "heat": "heat",
    "dry": "dry",
    "fan_only": "fan",
    "auto": "auto",
    "heat_cool": "auto",
}


def climate_details(data):
    """Modes, temperatures, fan speeds and swing."""
    offered = {MODE_NAMES.get(mode, mode) for mode in data["operationModes"]}
    modes = [name for name in ("cool", "heat", "dry", "fan", "auto") if name in offered]
    degrees = f"{number(data['minTemperature'])}–{number(data['maxTemperature'])} °{data['temperatureUnit']}"
    return [
        ", ".join(modes),
        degrees,
        str(len(data.get("fanModes") or []) or "–"),
        "yes" if data.get("swingModes") else "–",
    ]


def power(commands):
    """Whether turning on and off are two signals or the same one."""
    turn_on, turn_off = commands.get("on"), commands.get("off")
    if turn_on and turn_off:
        return "same signal" if turn_on == turn_off else "on and off"
    return "only on" if turn_on else "only off" if turn_off else "–"


def media_details(data):
    """What the player can do."""
    commands = data["commands"]
    sources = commands.get("sources") or {}
    channels = any(commands.get(key) for key in ("nextChannel", "previousChannel"))
    return [
        power(commands),
        "yes" if commands.get("volumeUp") else "–",
        "yes" if channels else "–",
        str(len(sources) or "–"),
    ]


def fan_details(data):
    """Speeds, oscillation and direction."""
    commands = data["commands"]
    return [
        str(len(data["speed"])),
        "yes" if commands.get("oscillate") else "–",
        "yes" if commands.get("forward") or commands.get("reverse") else "–",
    ]


def light_details(data):
    """Brightness and colour temperature."""
    commands = data["commands"]
    dims = (
        data.get("brightness") or commands.get("brighten") or commands.get("brightness")
    )
    warm = data.get("colorTemperature") or commands.get("colorTemperature")
    return [power(commands), "yes" if dims else "–", "yes" if warm else "–"]


DETAILS = {
    "climate": (["Modes", "Temperature", "Fan speeds", "Swing"], climate_details),
    "media_player": (["Power", "Volume", "Channels", "Sources"], media_details),
    "fan": (["Speeds", "Oscillation", "Direction"], fan_details),
    "light": (["Power", "Brightness", "Colour temperature"], light_details),
}


def origins():
    """Return where the files that are not from the SmartIR projects come from."""
    with open(os.path.join(ROOT, "upstream_sync.json"), encoding="utf-8") as file:
        found = {
            name: f"[Pull request](https://github.com/{source['pull'].replace('#', '/pull/')})"
            for name, source in json.load(file)["proposed"].items()
            if source["change"] == "new"
        }
    path = os.path.join(ROOT, "docs", "COMMUNITY_SOURCES.md")
    with open(path, encoding="utf-8") as file:
        for name in re.findall(r"^\| (\w+/\d+) \|", file.read(), re.MULTILINE):
            found[name] = "[Copies of SmartIR](COMMUNITY_SOURCES.md)"
    flipper = "[Flipper-IRDB](https://github.com/Lucaslhm/Flipper-IRDB)"
    found.update({f"media_player/{i}": flipper for i in range(3000, 3102)})
    found.update({f"light/{i}": flipper for i in range(3000, 3013)})
    generated = "[Generated](../README.md#air-conditioners-from-a-protocol)"
    found.update({"climate/9344": generated, "climate/9345": generated})
    found.update({"climate/1502": "This project", "media_player/1680": "This project"})
    return found


def load():
    """Return a row for each device file, by brand and number."""
    where = origins()
    rows = {}
    for kind in KINDS:
        folder = os.path.join(ROOT, "codes", kind)
        rows[kind] = []
        for name in os.listdir(folder):
            if not name.endswith(".json"):
                continue
            with open(os.path.join(folder, name), encoding="utf-8") as file:
                data = json.load(file)
            code = int(name[:-5])
            rows[kind].append(
                {
                    "kind": kind,
                    "code": code,
                    "brand": BRANDS.get(brand := data["manufacturer"].strip(), brand),
                    "models": ", ".join(
                        str(m).strip() for m in data["supportedModels"]
                    ),
                    "protocol": recognise(data, kind),
                    "details": DETAILS[kind][1](data),
                    "origin": where.get(f"{kind}/{code}", "SmartIR"),
                }
            )
        rows[kind].sort(key=lambda row: (row["brand"].casefold(), row["code"]))
    return rows


def link(row):
    """Return the number of a file, with a link to it."""
    return f"[{row['code']}](../codes/{row['kind']}/{row['code']}.json)"


def table(head, lines):
    """Return a Markdown table."""
    out = [f"| {' | '.join(head)} |", f"|{'---|' * len(head)}"]
    out += [
        "| " + " | ".join(cell.replace("|", "/") for cell in line) + " |"
        for line in lines
    ]
    return "\n".join(out)


def device_table(kind, rows):
    """Return the table of a kind of device."""
    head = ["Number", "Brand", "Models", "Protocol", *DETAILS[kind][0], "Origin"]
    return table(
        head,
        [
            [
                link(r),
                r["brand"],
                r["models"],
                r["protocol"],
                *r["details"],
                r["origin"],
            ]
            for r in rows
        ],
    )


def summary(rows):
    """Return docs/CODES.md."""
    every = [row for kind in KINDS for row in rows[kind]]
    brands = collections.defaultdict(lambda: collections.defaultdict(list))
    names = {}
    for row in every:
        key = row["brand"].casefold()
        names.setdefault(key, row["brand"])
        brands[key][row["kind"]].append(row)
    protocols = collections.defaultdict(list)
    for row in every:
        protocols[row["protocol"].split(" (")[0]].append(row)

    def brand_count(kind):
        return len({row["brand"].casefold() for row in rows[kind]})

    out = [
        "# The code library",
        "",
        MARK,
        "",
        f"{len(every)} device files of {len(brands)} brands. Each file has a number, which is what "
        "you choose when adding a device.",
        "",
        table(
            ["Type", "Files", "Brands", "Full table"],
            [
                [
                    title,
                    str(len(rows[kind])),
                    str(brand_count(kind)),
                    f"[{title}]({file})",
                ]
                for kind, (title, file) in KINDS.items()
            ],
        ),
        "",
        "- [Finding yours](#finding-yours)",
        "- [Protocols](#protocols)",
        "- [Index by brand](#index-by-brand)",
        "- [Where the files come from](#where-the-files-come-from)",
        "",
        "## Finding yours",
        "",
        "1. **If you have an infrared receiver**, let Home Assistant "
        "[recognise the remote](../README.md#recognising-the-remote): it is the surest way.",
        "2. **Look for the model of the remote**, not only the one of the equipment. It is usually "
        "written on the back or inside the battery cover, and many brands share the same remote.",
        "3. **If your model is not listed, try others of the same brand**, starting with the ones "
        "that have the same modes and temperatures. You can "
        "[try a code](../README.md#trying-the-code) before saving it.",
        "4. **If your brand is not listed**, try the files of other brands with the same protocol: "
        "many brands sell equipment made by someone else.",
        "",
        "The number is the same whichever transmitter you use, because the codes are converted when "
        "they are sent. The exceptions are the files whose protocol says *Radio* or *Xiaomi's own "
        "format*.",
        "",
        "## Protocols",
        "",
        "The protocol is the way a remote writes its orders. Two devices with the same protocol do "
        "not always obey the same codes, but they are the best candidates. It was recognised by "
        "the shape of the signals, so take it as a guide.",
        "",
    ]
    known = sorted(
        (name for name in protocols if name in ABOUT),
        key=lambda name: (-len(protocols[name]), name),
    )
    out.append(
        table(
            ["Protocol", "Files", "Used for", "Brands in the library", "Signal"],
            [
                [
                    name,
                    str(len(protocols[name])),
                    ", ".join(
                        KINDS[kind][0].lower().replace("tvs", "TVs")
                        for kind in KINDS
                        if any(row["kind"] == kind for row in protocols[name])
                    ),
                    ", ".join(
                        names[key]
                        for key in sorted(
                            {row["brand"].casefold() for row in protocols[name]}
                        )
                    ),
                    ABOUT[name],
                ]
                for name in known
            ],
        )
    )
    rest = len(protocols[UNKNOWN])
    out += [
        "",
        f"In the other {rest} files the protocol was not identified. They work the same: the "
        "signals are sent as they were captured.",
        "",
        "## Index by brand",
        "",
        table(
            ["Brand", *(title for title, _ in KINDS.values())],
            [
                [
                    names[key],
                    *(
                        ", ".join(link(r) for r in brands[key][kind]) or "–"
                        for kind in KINDS
                    ),
                ]
                for key in sorted(brands)
            ],
        ),
        "",
        "## Where the files come from",
        "",
    ]
    sources = collections.Counter(
        "Pull requests of SmartIR"
        if row["origin"].startswith("[Pull")
        else row["origin"]
        for row in every
    )
    about = {
        "SmartIR": "The two previous projects, with the work of their whole community",
        "Pull requests of SmartIR": "Contributed there and not merged yet. See "
        "[UPSTREAM_SYNC.md](UPSTREAM_SYNC.md)",
        "This project": "Captured from our own equipment",
    }
    details = {
        "[Copies": "Files that people had in their own copies of SmartIR. Checked on a computer, "
        "not on the devices by us",
        "[Flipper": "Remotes published under CC0, converted. Checked on a computer, not on the devices",
        "[Generated": "Made from the description of the protocol, without captures. Not tried on "
        "the devices",
    }
    out.append(
        table(
            ["Origin", "Files", "What they are"],
            [
                [
                    origin,
                    str(count),
                    about.get(origin)
                    or next(
                        text
                        for start, text in details.items()
                        if origin.startswith(start)
                    ),
                ]
                for origin, count in sources.most_common()
            ],
        )
    )
    return "\n".join(out) + "\n"


def pages():
    """Return the text that each page should have."""
    rows = load()
    result = {"CODES.md": summary(rows)}
    for kind, (_, name) in KINDS.items():
        with open(os.path.join(ROOT, "docs", name), encoding="utf-8") as file:
            text = file.read()
        start = text.index(MARK) if MARK in text else text.index("\n| File |") + 1
        result[name] = f"{text[:start]}{MARK}\n\n{device_table(kind, rows[kind])}\n"
    return result


def main():
    """Write the pages, or check them."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n", maxsplit=1)[0])
    parser.add_argument("--check", action="store_true", help="do not write anything")
    args = parser.parse_args()
    old = []
    for name, text in pages().items():
        path = os.path.join(ROOT, "docs", name)
        try:
            with open(path, encoding="utf-8") as file:
                same = file.read() == text
        except FileNotFoundError:
            same = False
        if same:
            continue
        old.append(name)
        if not args.check:
            with open(path, "w", encoding="utf-8") as file:
                file.write(text)
    print(
        ("Out of date: " if args.check else "Written: ") + (", ".join(old) or "nothing")
    )
    return 1 if args.check and old else 0


if __name__ == "__main__":
    sys.exit(main())
