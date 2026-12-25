#!/usr/bin/env python3
"""Generate whole air conditioner files from a protocol, without captures.

The signals come from infrared-protocols, the MIT library of Home Assistant:

    pip install infrared-protocols
    python3 tools/generate_climate.py noblex codes/climate/9344.json
    python3 tools/generate_climate.py hisense_arg codes/climate/9345.json
"""

import argparse
import json
import os
import sys

sys.path.insert(
    0,
    os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "custom_components", "smartir"
    ),
)

from code_converter import encode_from_pulses  # noqa: E402
from infrared_protocols.commands.noblex import (  # noqa: E402
    NoblexCommand,
    NoblexFanSpeed,
    NoblexMode,
)
from infrared_protocols.commands.whirlpool import (  # noqa: E402
    HisenseArgCommand,
    WhirlpoolFanSpeed,
    WhirlpoolMode,
)

FANS = ("auto", "low", "medium", "high")
SWINGS = {"off": False, "vertical": True}
MODES = {
    "heat_cool": "AUTO",
    "cool": "COOL",
    "heat": "HEAT",
    "dry": "DRY",
    "fan_only": "FAN_ONLY",
}
TEMPERATURES = range(16, 31)
END_PAUSE = 40000


def code(command):
    """Return a command as Broadlink Base64, with a pause at the end."""
    # The library marks the pauses with a minus sign; the converter wants lengths.
    pulses = [abs(pulse) for pulse in command.get_raw_timings()]
    return encode_from_pulses([*pulses, END_PAUSE], "Base64")


def table(build, fixed):
    """Every mode, fan speed, swing and temperature.

    In the modes of `fixed` the remote always sends the same temperature.
    """
    return {
        mode: {
            fan: {
                swing: (
                    {"-": code(build(mode, fan, on, 25))}
                    if mode in fixed
                    else {str(t): code(build(mode, fan, on, t)) for t in TEMPERATURES}
                )
                for swing, on in SWINGS.items()
            }
            for fan in FANS
        }
        for mode in MODES
    }


def noblex():
    """Noblex: every signal carries the whole state, the power included."""

    def build(mode, fan, swing, temperature):
        return NoblexCommand(
            mode=NoblexMode[MODES[mode]],
            temperature=temperature,
            fan=NoblexFanSpeed[fan.upper()],
            swing_v=swing,
        )

    off = NoblexCommand(mode=NoblexMode.COOL, temperature=24, power=False)
    return ("Noblex", ["NBX32H18N"]), {"off": code(off), **table(build, {"heat_cool"})}


def hisense_arg():
    """Hisense and BGH from Argentina: the same signal turns on and off.

    SmartIR sends it only when the state changes, because "on" and "off" are
    identical.
    """

    def build(mode, fan, swing, temperature):
        return HisenseArgCommand(
            mode=WhirlpoolMode[MODES[mode]],
            temperature=temperature,
            fan=WhirlpoolFanSpeed[fan.upper()],
            swing_v=swing,
        )

    power = code(
        HisenseArgCommand(
            mode=WhirlpoolMode.COOL, temperature=24, power_toggle=True, off_command=True
        )
    )
    names = (
        "BGH",
        ["Smart Control HPA-4911", "Hisense (Argentina)", "Tadiran (Argentina)"],
    )
    return names, {"on": power, "off": power, **table(build, {"fan_only"})}


PROTOCOLS = {"noblex": noblex, "hisense_arg": hisense_arg}


def main():
    """Write the file."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("protocol", choices=PROTOCOLS)
    parser.add_argument("output")
    args = parser.parse_args()
    (manufacturer, models), commands = PROTOCOLS[args.protocol]()
    data = {
        "manufacturer": manufacturer,
        "supportedModels": models,
        "supportedController": "Broadlink",
        "commandsEncoding": "Base64",
        "temperatureUnit": "C",
        "minTemperature": TEMPERATURES[0],
        "maxTemperature": TEMPERATURES[-1],
        "precision": 1,
        "operationModes": list(MODES),
        "fanModes": list(FANS),
        "swingModes": list(SWINGS),
        "commands": commands,
    }
    with open(args.output, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)
        file.write("\n")


if __name__ == "__main__":
    main()
