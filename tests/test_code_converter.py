"""Tests of the IR code converter; they do not need Home Assistant."""

import base64
import glob
import json
import pathlib

import pytest

import code_converter as cc

ROOT = pathlib.Path(__file__).resolve().parent.parent
# Header, eight bits and a closing gap, in microseconds.
SIGNAL = [9000, 4500] + [560, 560, 560, 1690] * 4 + [560, 40000]


def close(a, b, tolerance=45):
    """Whether two signals match within the rounding of the formats."""
    return len(a) == len(b) and all(
        abs(x - y) <= max(tolerance, 0.03 * x) for x, y in zip(a, b)
    )


def leaves(node):
    """Yield every command string of a device file."""
    if isinstance(node, dict):
        node = list(node.values())
    if isinstance(node, list):
        for item in node:
            yield from leaves(item)
    else:
        yield node


@pytest.mark.parametrize("source", cc.ALL_ENCODINGS)
@pytest.mark.parametrize("target", cc.ALL_ENCODINGS)
def test_every_pair_of_encodings_keeps_the_signal(source, target):
    code = cc.encode_from_pulses(SIGNAL, source)
    converted = cc.convert(code, source, target)
    assert close(SIGNAL, cc.decode_to_pulses(converted, target))


def test_same_encoding_is_untouched():
    assert cc.convert("JgAEAA", cc.ENC_BASE64, cc.ENC_BASE64) == "JgAEAA"


def test_missing_base64_padding_is_tolerated():
    code = cc.encode_from_pulses(SIGNAL + [560], cc.ENC_BASE64)
    raw = base64.b64decode(code)
    unpadded = base64.b64encode(raw + b"\0" * (4 - len(raw) % 3)).decode().rstrip("=")
    assert len(unpadded) % 4
    assert cc.decode_to_pulses(unpadded, cc.ENC_BASE64)


def test_extra_base64_padding_is_tolerated():
    code = cc.encode_from_pulses(SIGNAL, cc.ENC_BASE64).rstrip("=")
    for extra in ("=", "==", "===", "===="):
        assert close(SIGNAL, cc.decode_to_pulses(code + extra, cc.ENC_BASE64))


def test_radio_packets_only_go_to_broadlink():
    packet = base64.b64encode(b"\xb2\x00\x04\x00\x10\x10\x10\x10").decode()
    assert cc.convert(packet, cc.ENC_BASE64, cc.ENC_BASE64) == packet
    with pytest.raises(ValueError, match="RF"):
        cc.convert(packet, cc.ENC_BASE64, cc.ENC_TUYA)
    # The Infrared entities of Home Assistant take the timings directly.
    with pytest.raises(ValueError, match="RF"):
        cc.decode_to_pulses(packet, cc.ENC_BASE64)


def test_hex_and_base64_are_the_same_packet():
    packet = b"\xb2\x05\x04\x00\x10\x10\x10\x10"
    assert (
        base64.b64decode(cc.convert(packet.hex(), cc.ENC_HEX, cc.ENC_BASE64)) == packet
    )


def test_tuya_codes_labelled_raw_are_recognised():
    tuya = cc.encode_from_pulses(SIGNAL, cc.ENC_TUYA)
    assert cc.effective_encoding(tuya, cc.ENC_RAW) == cc.ENC_TUYA
    assert cc.effective_encoding(json.dumps(SIGNAL), cc.ENC_RAW) == cc.ENC_RAW


def test_labels_of_the_library():
    """Tuya files are detected as such, and Xiaomi and MQTT ones never are."""
    for path in glob.glob(str(ROOT / "codes" / "*" / "*.json")):
        data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
        controller = data["supportedController"]
        if data["commandsEncoding"] != cc.ENC_RAW:
            continue
        for code in leaves(data["commands"]):
            found = cc.effective_encoding(code, cc.ENC_RAW)
            if controller == "UFOR11":
                assert found == cc.ENC_TUYA, path
            elif controller in ("Xiaomi", "MQTT"):
                assert found == cc.ENC_RAW, path


def test_carrier_is_kept():
    assert cc.carrier_frequency("0000 0073 0001 0000 0010 0010", cc.ENC_PRONTO) == 36045
    assert cc.carrier_frequency(json.dumps(SIGNAL), cc.ENC_RAW) == 38000


def test_a_packet_that_repeats_itself_is_sent_that_many_times():
    """Byte 1 of a Broadlink packet; the other transmitters know nothing of it."""
    once = cc.encode_from_pulses(SIGNAL, cc.ENC_BASE64)
    packet = bytearray(base64.b64decode(once))
    packet[1] = 5
    repeated = base64.b64encode(packet).decode()
    single = cc.decode_to_pulses(once, cc.ENC_BASE64)
    assert cc.decode_to_pulses(repeated, cc.ENC_BASE64) == single * 6
    assert cc.decode_to_pulses(repeated, cc.ENC_BASE64, repeats=False) == single
    # To a Broadlink it goes as it is; to the others, repeated.
    assert cc.convert(repeated, cc.ENC_BASE64, cc.ENC_BASE64) == repeated
    tuya = cc.convert(repeated, cc.ENC_BASE64, cc.ENC_TUYA)
    assert close(cc.decode_to_pulses(tuya, cc.ENC_TUYA), single * 6)


def test_the_library_codes_that_repeat_themselves():
    found = 0
    for path in glob.glob(str(ROOT / "codes" / "media_player" / "*.json")):
        data = json.load(open(path, encoding="utf-8"))
        if data["commandsEncoding"] != cc.ENC_BASE64:
            continue
        for code in leaves(data["commands"]):
            packet = base64.b64decode(code + "=" * (-len(code) % 4))
            if packet[0] == 0x26 and packet[1]:
                found += 1
                whole = cc.decode_to_pulses(code, cc.ENC_BASE64)
                once = cc.decode_to_pulses(code, cc.ENC_BASE64, repeats=False)
                assert whole == once * (packet[1] + 1)
    assert found == 21


@pytest.mark.parametrize(
    "code",
    [
        json.dumps([500] * (cc.MAX_PULSES + 1)),
        json.dumps([9000, 4500, 560, cc.MAX_PULSE + 1] + [560] * 20),
        "9000 4500 " + "560 " * cc.MAX_CODE_LENGTH,
    ],
)
def test_codes_beyond_the_limits_are_refused(code):
    with pytest.raises(ValueError):
        cc.decode_to_pulses(code, cc.ENC_RAW)
    # The largest of the library are far below them.
    assert cc.MAX_PULSES > 3 * 1096 and cc.MAX_CODE_LENGTH > 4 * 11522


def test_a_tuya_code_that_expands_without_end_is_refused():
    # A long literal, then copies of it again and again.
    block = bytes([31]) + bytes(32) + bytes([0xE0, 0xFF, 0x00]) * 400
    with pytest.raises(ValueError):
        cc.decode_to_pulses(base64.b64encode(block).decode(), cc.ENC_TUYA)
