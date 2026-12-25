"""Tests of the converter of Flipper Zero remotes."""

import json
import sys

import convert_flipper as flipper
import pytest
from conftest import ROOT

pytest.importorskip("homeassistant")

from custom_components.smartir.code_converter import decode_to_pulses  # noqa: E402
from custom_components.smartir.recognize import signature  # noqa: E402


def button(name, protocol, address, command):
    def text(number):
        return number.to_bytes(4, "little").hex(" ").upper()

    return (
        f"name: {name}\ntype: parsed\nprotocol: {protocol}\n"
        f"address: {text(address)}\ncommand: {text(command)}\n# \n"
    )


def remote(*buttons):
    return "Filetype: IR signals file\nVersion: 1\n# A remote: test\n#\n" + "".join(
        buttons
    )


def raw(name, *pulses, frequency=38000):
    data = " ".join(map(str, pulses))
    return f"name: {name}\ntype: raw\nfrequency: {frequency}\ndata: {data}\n#\n"


def pulses(text, **options):
    return flipper.button_pulses(flipper.read_buttons(text)[0], **options)


# Volume up of remotes captured by other people that are in the library.
@pytest.mark.parametrize(
    ("protocol", "address", "command", "code"),
    [
        ("NEC", 0x04, 0x02, 1040),  # LG
        ("NECext", 0xBF00, 0xE916, 1680),  # Top House
        ("Samsung32", 0x07, 0x07, 1060),
        ("SIRC", 0x01, 0x12, 1020),  # Sony
        ("RC5", 0x01, 0x10, 1440),
        ("RC6", 0x00, 0x10, 1003),  # Philips
        ("RCA", 0x0F, 0xF4, 1260),
        ("Kaseikyo", 0x325441, 0x170, 1660),
    ],
)
def test_signals_match_captured_ones(protocol, address, command, code):
    path = ROOT / f"codes/media_player/{code}.json"
    data = json.loads(path.read_text())
    captured = decode_to_pulses(data["commands"]["volumeUp"], data["commandsEncoding"])
    made = pulses(remote(button("Vol_up", protocol, address, command)))
    assert signature(made) == signature(captured) is not None


@pytest.mark.parametrize("protocol", list(flipper._PROTOCOLS))
def test_every_protocol_gives_a_complete_signal(protocol):
    codes = [pulses(remote(button("A", protocol, 1, n))) for n in range(1, 60)]
    assert all(len(code) % 2 and min(code) > 0 for code in codes)
    assert len(set(map(tuple, codes))) == 59


def test_nec_repeats():
    text = remote(button("Power", "NEC", 4, 8))
    assert pulses(text, repeats=2)[:67] == pulses(text)
    first, second = pulses(text, repeats=2)[67:71], pulses(text, repeats=2)[71:]
    assert first[1:] == second[1:] == [9000, 2250, 560]
    assert sum(pulses(text)) + first[0] == 110000 == sum(first[1:]) + second[0]


def test_raw_signals():
    frame = [9000, 4500, 560, 1690, 560, 560, 560]
    assert pulses(remote(raw("A", *frame, 40000))) == frame
    # What comes after a long silence is another press.
    assert pulses(remote(raw("A", *frame, 900000, *frame))) == frame
    # A button held while capturing.
    held = [*frame, 40000] * 9 + frame
    assert pulses(remote(raw("A", *held))) == ([*frame, 40000] * 4)[:-1]
    for bad in (raw("A", 1, 2), raw("A", *frame, frequency=455000)):
        with pytest.raises(ValueError):
            pulses(remote(bad))


def nec(*names):
    return remote(*(button(name, "NEC", 4, n) for n, name in enumerate(names)))


def test_media_player():
    names = "Power Vol_up Vol_dn Mute Ch_next Ch_prev 1 hdmi_2 Next Next".split()
    data, warnings = flipper.device(nec(*names), "media_player", "Acme", ["A1"])
    commands = data["commands"]
    assert commands["on"] == commands["off"] and not warnings
    assert set(commands) == {
        *("on", "off", "volumeUp", "volumeDown", "mute"),
        *("nextChannel", "previousChannel", "sources"),
    }
    assert list(commands["sources"]) == ["Channel 1", "HDMI 2", "Next", "Next 2"]
    # Without channels, the tracks take their place.
    commands, _ = flipper.convert(
        flipper.read_buttons(nec("Power_on", "Power_off", "Next", "Prev")),
        "media_player",
    )
    assert set(commands) == {"on", "off", "nextChannel", "previousChannel"}
    assert commands["on"] != commands["off"]


def test_light():
    names = ("On", "Off", "Brightness_up", "Brightness_dn", "6500k", "3000k", "Red")
    data, _ = flipper.device(nec(*names), "light", "Acme", ["L1"], "Tuya")
    assert len(data["brightness"]) == 10
    assert data["colorTemperature"] == [3000, 6500]
    assert list(data["commands"]["colorTemperature"]) == ["3000", "6500"]
    assert "Red" in data["commands"] and data["supportedController"] == "MQTT"
    data, warnings = flipper.device(nec("On", "Off", "Dim"), "light", "Acme", ["L1"])
    assert data["brightness"] == [] and "dim" not in data["commands"]
    assert len(warnings) == 1


def test_damaged_buttons_are_left_out():
    text = nec("Power") + "name: Odd\ntype: parsed\nprotocol: Unheard\n#\n"
    data, warnings = flipper.device(text, "media_player", "Acme", ["A1"])
    assert set(data["commands"]) == {"on", "off"}
    assert len(warnings) == 1 and "Odd" in warnings[0]


def test_command_line(tmp_path, monkeypatch, capsys):
    source, target = tmp_path / "tv.ir", tmp_path / "9100.json"
    source.write_text(nec("Power", "Vol_up", "Vol_dn", "Input"))
    arguments = [str(source), str(target), "--manufacturer", "Acme", "--model", "A1"]
    monkeypatch.setattr(sys, "argv", ["convert_flipper.py", *arguments])
    flipper.main()
    assert json.loads(target.read_text())["supportedModels"] == ["A1"]
    assert "Sources: Input" in capsys.readouterr().out
    with pytest.raises(SystemExit):  # it does not overwrite a file
        flipper.main()
    source.write_text("something else")
    target.unlink()
    with pytest.raises(SystemExit):
        flipper.main()
    assert not target.exists()
