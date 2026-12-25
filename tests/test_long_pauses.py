"""Codes with pauses that do not fit in the 16 bits of a Tuya blaster."""

import asyncio
import json

import pytest

pytest.importorskip("homeassistant")

import code_converter as cc  # noqa: E402
from conftest import ROOT  # noqa: E402
from custom_components.smartir import controller  # noqa: E402


@pytest.mark.parametrize("number", [1390, 1832])
def test_long_pauses_are_shortened(monkeypatch, number):
    """Only the pauses over the limit change; the signal stays the same."""
    data = json.loads((ROOT / f"codes/climate/{number}.json").read_text())
    code, encoding = data["commands"]["off"], data["commandsEncoding"]
    sent = []

    async def send(_hass, _entity, command):
        sent.append(command.get_raw_timings())

    monkeypatch.setattr(controller, "async_send_command", send)
    emitter = object.__new__(controller.InfraredController)
    emitter.hass, emitter._encoding = None, encoding
    emitter._conf = lambda _key: "infrared.blaster"
    asyncio.run(emitter._send_one(code))

    pulses = cc.decode_to_pulses(code, encoding)
    assert max(pulses) > 0xFFFF
    assert [abs(t) for t in sent[0]] == [min(p, 0xFFFF) for p in pulses]
