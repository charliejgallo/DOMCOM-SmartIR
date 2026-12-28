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
    emitter._holds_long_pauses = lambda: False
    asyncio.run(emitter._send_one(code))

    pulses = cc.decode_to_pulses(code, encoding)
    assert max(pulses) > 0xFFFF
    assert [abs(t) for t in sent[0]] == [min(p, 0xFFFF) for p in pulses]


@pytest.mark.parametrize("holds", [False, True])
def test_a_pause_between_two_messages(monkeypatch, holds):
    """It is shortened only for the emitters that cannot hold it."""
    message = [3000, 1500] + [500, 500, 500, 1200] * 8 + [500]
    pulses = message + [90000] + message + [120000]
    sent = []

    async def send(_hass, _entity, command):
        sent.append(command.get_raw_timings())

    monkeypatch.setattr(controller, "async_send_command", send)
    emitter = object.__new__(controller.InfraredController)
    emitter.hass, emitter._encoding = None, cc.ENC_RAW
    emitter._conf = lambda _key: "infrared.blaster"
    emitter._holds_long_pauses = lambda: holds
    asyncio.run(emitter._send_one(json.dumps(pulses)))

    expected = pulses if holds else [min(p, 0xFFFF) for p in pulses]
    assert [abs(t) for t in sent[0]] == expected
    # Marks stay positive and spaces negative, and the messages are whole.
    assert all((t > 0) == (i % 2 == 0) for i, t in enumerate(sent[0]))
    assert [abs(t) for t in sent[0][: len(message)]] == message
