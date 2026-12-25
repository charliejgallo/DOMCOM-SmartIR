"""The generated air conditioners must match what the tool writes today."""

import json
import pathlib
import sys

import pytest

pytest.importorskip("infrared_protocols.commands.noblex")

ROOT = pathlib.Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import generate_climate  # noqa: E402
from code_converter import decode_to_pulses  # noqa: E402


@pytest.mark.parametrize(
    ("protocol", "number"), [("noblex", 9344), ("hisense_arg", 9345)]
)
def test_same_as_the_library(protocol, number):
    """Nobody edited the file by hand, and the protocol did not change."""
    data = json.loads((ROOT / f"codes/climate/{number}.json").read_text())
    names, commands = generate_climate.PROTOCOLS[protocol]()
    assert (data["manufacturer"], data["supportedModels"]) == names
    assert data["commands"] == commands


def test_pauses_are_kept():
    """The pauses between pulses are not lost when saving."""
    pulses = decode_to_pulses(generate_climate.noblex()[1]["off"], "Base64")
    assert pulses[1] == pytest.approx(4500, abs=50)
    assert 20000 == pytest.approx(max(pulses[2:-1]), abs=50)


def test_hisense_power_is_the_same_signal():
    """SmartIR relies on it to send the signal only when the state changes."""
    commands = generate_climate.hisense_arg()[1]
    assert commands["on"] == commands["off"]
