"""Damage in the device files that can be seen without knowing the protocol."""

import base64
import json
import pathlib

import pytest

CODES = pathlib.Path(__file__).parent.parent / "codes"

# First byte of a Broadlink packet: infrared, and the kinds of radio.
PACKETS = {0x26, 0x78, 0x79, 0xB1, 0xB2, 0xD7}

# Broken in the project they come from, with nothing to rebuild them from.
KNOWN = {
    ("fan/1000", "reverse/lowest"),
    ("media_player/1380", "sources/LEFT"),
}


def _commands(node, path=()):
    if isinstance(node, dict):
        for key, value in node.items():
            yield from _commands(value, (*path, key))
    elif isinstance(node, list):
        for value in node:
            yield from _commands(value, path)
    else:
        yield "/".join(path), node


def _damage(code, encoding):
    """Return what is wrong with a code, or None."""
    if not isinstance(code, str) or not code.strip():
        return "is empty"
    text = code.strip()
    if encoding == "Raw" and text.startswith("["):
        try:
            timings = json.loads(text)
        except ValueError:
            return "is not a complete list"
        if not timings:
            return "is empty"
        if any(value < 0 for value in timings) and any(
            (value > 0) != (index % 2 == 0) for index, value in enumerate(timings)
        ):
            return "does not alternate pulses and pauses"
    if encoding == "Base64":
        text = "".join(text.split()).rstrip("=")
        try:
            data = base64.b64decode(text + "=" * (-len(text) % 4), validate=True)
        except ValueError:
            return "is not Base64"
        if len(data) < 5 or data[0] not in PACKETS:
            return "is not a Broadlink packet"
        if len(data) - 4 < int.from_bytes(data[2:4], "little"):
            return "is cut short"
    return None


@pytest.mark.parametrize("kind", ["climate", "fan", "light", "media_player"])
def test_the_signals_are_complete(kind):
    damaged = []
    for file in sorted((CODES / kind).glob("*.json")):
        device = json.loads(file.read_text(encoding="utf-8"))
        if device["supportedController"] == "Xiaomi":
            continue
        for path, code in _commands(device["commands"]):
            what = _damage(code, device["commandsEncoding"])
            if what and (f"{kind}/{file.stem}", path) not in KNOWN:
                damaged.append(f"{kind}/{file.stem} {path} {what}")
    assert not damaged, damaged[:20]
