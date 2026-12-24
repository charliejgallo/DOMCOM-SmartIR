"""Tests of how the import tool adapts climate files of the original project."""

import json

import sync_upstream as sync
from conftest import ROOT


def _file(**changes):
    code = json.loads((ROOT / "codes/climate/1000.json").read_text())["commands"]["off"]
    data = {
        "manufacturer": "Test", "supportedModels": ["One"],
        "supportedController": "Broadlink", "commandsEncoding": "Base64",
        "minTemperature": 17, "maxTemperature": 18, "precision": 1,
        "operationModes": ["cool", "fan"], "fanModes": ["low", "high"],
        "commands": {
            "off": code,
            "cool": {f: {"17": code, "18": code} for f in ("low", "high")},
            "fan": {f: {"17": code, "18": code} for f in ("low", "high")},
        },
    }
    data.update(changes)
    return data, code


def test_a_valid_file_is_not_repaired():
    data, _ = _file()
    fixed, dropped = sync.prepare(data, "climate")
    assert fixed == sync.normalize(data, "climate")
    assert dropped == []


def test_buttons_modes_and_comments_are_left_out():
    data, code = _file(operationModes=["cool", "fan", "ion", "missing"])
    data["commands"].update(led=code, ion={"low": {"17": code}})
    data["commands"]["cool"]["low"]["_comment"] = "same as high"
    fixed, dropped = sync.prepare(data, "climate")
    assert sync.validate(fixed, "climate")[0]
    assert fixed["operationModes"] == ["cool", "fan_only"]
    assert fixed["commands"]["cool"]["low"] == {"17": code, "18": code}
    assert set(dropped) == {"ion", "missing", "led"}


def test_missing_levels_and_other_names():
    data, code = _file()
    data["commands"]["fan"] = {"fan_low": code, "fan_high": code}
    data["commands"]["cool"]["high"] = {"cool_high_17": code, "18": ""}
    fixed, _ = sync.prepare(data, "climate")
    assert sync.validate(fixed, "climate")[0]
    assert fixed["commands"]["fan_only"] == {"low": {"-": code}, "high": {"-": code}}
    assert fixed["commands"]["cool"]["high"] == {"17": code}


def test_a_file_without_off_stays_rejected():
    data, _ = _file()
    data["commands"]["off"] = ""
    fixed, _ = sync.prepare(data, "climate")
    assert not sync.validate(fixed, "climate")[0]
