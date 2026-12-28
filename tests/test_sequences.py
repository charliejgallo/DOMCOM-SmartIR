"""Commands made of several codes, which need a pause between them."""

import asyncio
import json

import pytest

pytest.importorskip("homeassistant")

from conftest import ROOT  # noqa: E402
from custom_components.smartir import controller  # noqa: E402


def record(monkeypatch, command):
    """Send a command through an infrared emitter and return what happened."""
    events = []

    async def send(_hass, _entity, _command):
        events.append("code")

    async def sleep(seconds):
        events.append(seconds)

    monkeypatch.setattr(controller, "async_send_command", send)
    monkeypatch.setattr(controller.asyncio, "sleep", sleep)
    monkeypatch.setattr(
        controller.InfraredController, "_holds_long_pauses", lambda self: False
    )
    data = {"controller_type": "Infrared", "infrared_entity": "infrared.blaster"}
    asyncio.run(controller.get_controller(None, "Base64", data, 0.3).send(command))
    return events


def test_pause_between_the_codes_of_a_command(monkeypatch):
    data = json.loads((ROOT / "codes/media_player/1300.json").read_text())
    hdmi = data["commands"]["sources"]["HDMI"]
    assert len(hdmi) == 5
    assert record(monkeypatch, hdmi) == ["code", *[0.3, "code"] * 4]
    assert record(monkeypatch, data["commands"]["volumeUp"]) == ["code"]
