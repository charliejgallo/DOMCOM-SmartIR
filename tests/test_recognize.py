"""Reading the signals of remotes that do not use the usual coding."""

import json
import random

import pytest

pytest.importorskip("homeassistant")

from conftest import ROOT  # noqa: E402
from custom_components.smartir.code_converter import decode_to_pulses  # noqa: E402
from custom_components.smartir.philips import alternate, with_toggle  # noqa: E402
from custom_components.smartir.recognize import _commands, signature  # noqa: E402


def captured(pulses, seed=1):
    """Return the signal as a receiver hears it: longer marks, some jitter."""
    noise = random.Random(seed)
    return [
        max(60, pulse * noise.gauss(1, 0.02) + (50 if index % 2 == 0 else -50))
        for index, pulse in enumerate(pulses)
    ]


def sony(command, device, times=3):
    """Return a signal whose marks carry the bits."""
    number, frame = command | device << 7, [2400, 600]
    for bit in range(12):
        frame += [1200 if number >> bit & 1 else 600, 600]
    frame[-1] = 45000 - sum(frame[:-1])
    return frame * times


def from_steps(steps, step):
    """Return the lengths of the runs of on and off."""
    pulses, last = [], "0"
    for value in steps.strip("0"):
        if value == last:
            pulses[-1] += step
        else:
            pulses.append(step)
            last = value
    return pulses


def rc5(command, device, toggle):
    bits = f"11{toggle}{device:05b}{command:06b}"
    return from_steps("".join("01" if b == "1" else "10" for b in bits), 889)


def rc6(command, device, toggle):
    data = "".join("10" if b == "1" else "01" for b in f"1000{device:08b}{command:08b}")
    middle = "1100" if toggle else "0011"
    return from_steps("11111100" + data[:8] + middle + data[8:], 444)


def test_sony():
    for device in (1, 16, 26):
        read = {signature(sony(command, device)) for command in range(128)}
        assert None not in read and len(read) == 128
        assert all(bits[0].startswith("marks ") for bits in read)
    volume = signature(sony(18, 1))
    assert signature(captured(sony(18, 1))) == volume
    # Held for longer, and released in the middle of a frame.
    assert signature(captured(sony(18, 1, times=8)[:-9])) == volume


@pytest.mark.parametrize("remote", [rc5, rc6])
def test_philips(remote):
    """The bit that changes with every press is left out."""
    read = {signature(remote(command, 0, 0)) for command in range(64)}
    assert None not in read and len(read) == 64
    for command in range(64):
        first, second = remote(command, 0, 0), remote(command, 0, 1)
        assert first != second
        assert signature(captured(first)) == signature(captured(second, 2))


def test_the_known_remotes_can_be_read():
    """Files that could not be read, or whose keys were mixed up."""
    for path, keys in {
        "media_player/1001": 24,  # Philips, RC5
        "media_player/1003": 45,  # Philips, RC6
        "media_player/7020": 20,  # Sony
        "light/1000": 7,  # Iris Ohyama
        "fan/1040": 4,  # Lucci Air
    }.items():
        data = json.loads((ROOT / "codes" / f"{path}.json").read_text())
        read = {
            signature(decode_to_pulses(code, data["commandsEncoding"]))
            for _, code in _commands(data["commands"])
        }
        assert None not in read, path
        assert len(read) >= keys, (path, len(read))


def test_the_temperatures_are_told_apart():
    """Fisher has long pauses at both ends; Viomi, spaces of four lengths."""
    for number, node in (("2640", ("cool", "low")), ("8720", ("cool", "auto"))):
        data = json.loads((ROOT / f"codes/climate/{number}.json").read_text())
        codes = data["commands"]
        for key in node:
            codes = codes[key]
        read = [
            signature(decode_to_pulses(code, data["commandsEncoding"]))
            for code in (data["commands"]["off"], *codes.values())
        ]
        assert None not in read, number
        assert len(set(read)) == len(set(codes.values())) + 1, number


@pytest.mark.parametrize("remote", [rc5, rc6])
def test_the_next_press_of_a_philips_remote(remote):
    """Changing the toggle gives what the remote sends the next time."""
    gap = [90000]
    for command in range(64):
        first, second = remote(command, 5, 0), remote(command, 5, 1)
        assert with_toggle(first, 0) is None
        assert with_toggle(first, 1) == second
        assert with_toggle(second, 0) == first
        assert with_toggle(first + gap + first, 1) == second + gap + second


def test_only_the_toggle_is_changed():
    data = json.loads((ROOT / "codes/media_player/1003.json").read_text())
    code = data["commands"]["volumeUp"]
    both = {alternate(code, "Base64", value) for value in (0, 1)}
    assert code in both and len(both) == 2
    assert len({signature(decode_to_pulses(c, "Base64")) for c in both}) == 1
    for path in ("media_player/7020", "media_player/1040", "climate/1390"):
        data = json.loads((ROOT / "codes" / f"{path}.json").read_text())
        code, encoding = data["commands"]["off"], data["commandsEncoding"]
        assert alternate(code, encoding, 0) == alternate(code, encoding, 1) == code


def test_a_capture_with_an_empty_timing_is_not_read():
    """It comes from a damaged capture, and used to end in an error."""
    signal = sony(21, 1)
    assert signature(signal) is not None
    assert signature(signal[:10] + [0] + signal[11:]) is None
    assert signature([0] * 40) is None
