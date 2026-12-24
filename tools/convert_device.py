#!/usr/bin/env python3
"""Offline converter for SmartIR device files.

Rewrites every IR code inside a SmartIR device JSON from one encoding to
another, so you can pre-generate (for example) a Tuya/UFO-R11 or ESPHome
version of a device file that was originally authored for Broadlink.

Runtime conversion inside the component makes this optional, but it is handy
if you prefer files that already carry the target encoding.

Usage:
    python3 tools/convert_device.py INPUT.json OUTPUT.json --to Tuya
    python3 tools/convert_device.py INPUT.json OUTPUT.json --to Raw --from Base64

Target encodings: Base64 or Hex (Broadlink), Raw (ESPHome/MQTT), Tuya
(UFO-R11/ZS06), Pronto (Xiaomi/LOOKin).
"""

import argparse
import json
import os
import sys

sys.path.insert(
    0, os.path.join(os.path.dirname(__file__), "..", "custom_components", "smartir")
)
import code_converter as cc  # noqa: E402

# Maps a target encoding to the controller name SmartIR expects for it.
ENCODING_CONTROLLER = {
    cc.ENC_BASE64: "Broadlink",
    cc.ENC_HEX: "Broadlink",
    cc.ENC_RAW: "ESPHome",
    cc.ENC_TUYA: "UFOR11",
    cc.ENC_PRONTO: "Xiaomi",
}


def _convert_commands(node, src, dst):
    if isinstance(node, dict):
        return {k: _convert_commands(v, src, dst) for k, v in node.items()}
    if isinstance(node, list):
        return [_convert_commands(v, src, dst) for v in node]
    if isinstance(node, str):
        return cc.convert(node, src, dst)
    return node


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input")
    parser.add_argument("output")
    parser.add_argument(
        "--to", dest="target", required=True, choices=cc.ALL_ENCODINGS
    )
    parser.add_argument(
        "--from",
        dest="source",
        choices=cc.ALL_ENCODINGS,
        help="override the source encoding (default: the file's commandsEncoding)",
    )
    args = parser.parse_args()

    with open(args.input, encoding="utf-8") as fh:
        data = json.load(fh)

    src = args.source or data.get("commandsEncoding")
    if src not in cc.ALL_ENCODINGS:
        parser.error(
            "Could not determine source encoding; pass --from explicitly "
            "(file commandsEncoding was %r)" % src
        )

    data["commands"] = _convert_commands(data.get("commands", {}), src, args.target)
    data["commandsEncoding"] = args.target
    data["supportedController"] = ENCODING_CONTROLLER[args.target]

    with open(args.output, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=4, ensure_ascii=False)

    print("Converted %s (%s) -> %s (%s)" % (args.input, src, args.output, args.target))


if __name__ == "__main__":
    main()
