"""Universal IR code converter for SmartIR.

This module decouples the *encoding a code is stored in* from the *controller
that finally transmits it*. Every supported wire format is decoded to a single
canonical representation and re-encoded from it, so a code authored for one
device (e.g. a Broadlink Base64 packet) can be emitted by any other device
(e.g. an ESPHome node or a Tuya UFO-R11 / ZS06 blaster).

Canonical representation
------------------------
A list of *unsigned* pulse durations in microseconds, alternating
``[mark, space, mark, space, ...]`` and starting with a mark. This is the
natural form for Broadlink and Tuya; ESPHome's signed convention (mark
positive, space negative) is applied only at the encode step.
"""

import base64
import binascii
import json
import re
import struct

# --- Encoding identifiers (values allowed in `commandsEncoding`) -------------

ENC_BASE64 = "Base64"  # Broadlink base64 packet
ENC_HEX = "Hex"  # Broadlink packet as a hex string
ENC_PRONTO = "Pronto"  # Pronto hex string
ENC_RAW = "Raw"  # raw microsecond list (JSON array or separated string)
ENC_TUYA = "Tuya"  # Tuya / UFO-R11 base64 (FastLZ-compressed)

ALL_ENCODINGS = [ENC_BASE64, ENC_HEX, ENC_PRONTO, ENC_RAW, ENC_TUYA]

# Broadlink stores each duration as us * 269/8192 (1 unit ~= 30.45 us).
_BROADLINK_TO_US = 8192.0 / 269.0
_BROADLINK_FROM_US = 269.0 / 8192.0

# First byte of an infrared packet; 0xB2/0xD7 and others are radio frequency.
_BROADLINK_IR_HEADER = b"\x26"
# Pause between the copies of a packet that repeats itself and ends in a mark.
_REPEAT_GAP = 40_000

# Pronto gives the carrier period in units of this many microseconds.
_PRONTO_UNIT = 0.241246

# The stored formats other than Pronto do not record the carrier.
DEFAULT_CARRIER = 38000

# Limits of a code, several times beyond the largest of the library: a file
# made on purpose cannot take all the memory or the time.
MAX_CODE_LENGTH = 50_000  # characters of the stored text
MAX_PULSES = 4_000  # timings of a signal
MAX_PULSE = 2_000_000  # microseconds; a Broadlink packet holds no more


# --- base64 ------------------------------------------------------------------


def _b64decode(text: str) -> bytes:
    """Decode base64 the way Home Assistant's Broadlink integration does.

    Thousands of codes in the community device files have lost their trailing
    ``=`` padding, or have more than they need (and some carry stray
    whitespace). HA pads them before decoding, so they work when sent to a
    Broadlink as-is — but a strict ``b64decode`` rejects them, which broke
    every conversion of those codes to another controller (Tuya, ESPHome).
    """
    text = "".join(text.split()).rstrip("=")
    remainder = len(text) % 4
    if remainder == 1:
        # No amount of padding fixes this: a character was lost or added.
        raise ValueError("Truncated or corrupt base64 (length %d)" % len(text))
    if remainder:
        text += "=" * (4 - remainder)
    return base64.b64decode(text)


# --- Broadlink ---------------------------------------------------------------


def _broadlink_to_pulses(data: bytes, repeats: bool = True) -> list:
    """Decode a raw Broadlink packet (already base64/hex decoded) to pulses.

    The second byte says how many more times the device sends the packet. The
    other transmitters know nothing of it, so the signal is repeated here.
    """
    if len(data) < 4:
        raise ValueError("Broadlink packet too short")
    if data[:1] != _BROADLINK_IR_HEADER:
        raise ValueError(
            "Not an infrared Broadlink packet (RF or corrupt); "
            "it can only be sent by a Broadlink device"
        )
    length = data[2] | (data[3] << 8)
    payload = data[4 : 4 + length]
    pulses = []
    i = 0
    n = len(payload)
    while i < n:
        value = payload[i]
        i += 1
        if value == 0:
            if i + 1 >= n:
                break
            value = (payload[i] << 8) | payload[i + 1]
            i += 2
        pulses.append(int(round(value * _BROADLINK_TO_US)))
    times = data[1] + 1
    if repeats and times > 1 and pulses and len(pulses) * times <= MAX_PULSES:
        if len(pulses) % 2:
            pulses.append(_REPEAT_GAP)  # it ended in a mark: part the copies
        pulses = pulses * times
    return pulses


def _pulses_to_broadlink(pulses: list, repeat: int = 0) -> bytes:
    """Encode pulses into a raw Broadlink IR packet."""
    body = bytearray()
    for pulse in pulses:
        value = int(round(pulse * _BROADLINK_FROM_US))
        if value < 1:
            value = 1
        if value < 256:
            body += struct.pack(">B", value)
        else:
            body += b"\x00" + struct.pack(">H", min(value, 0xFFFF))

    packet = bytearray([0x26, repeat & 0xFF])
    packet += struct.pack("<H", len(body))
    packet += body
    packet += b"\x0d\x05"
    # Pad to a multiple of 16 (the remote integration AES-encrypts the payload).
    remainder = (len(packet) + 4) % 16
    if remainder:
        packet += bytes(16 - remainder)
    return bytes(packet)


# --- Tuya / UFO-R11 (ZS06) ---------------------------------------------------
#
# Tuya IR blasters carry the signal as a little-endian uint16 microsecond
# stream, wrapped in a FastLZ-style compression and base64 encoded. The device
# accepts uncompressed (literal-only) streams too, so encoding uses level 0 for
# robustness while decoding understands the full format. The format was
# documented by the community:
# https://gist.github.com/mildsunrise/1d576669b63a260d2cff35fda63ec0b5


def _tuya_decompress(data: bytes) -> bytes:
    """Expand the blocks of a Tuya code.

    The top three bits of a block's first byte select its type: zero is a
    literal run, anything else copies bytes that were already written.
    """
    out = bytearray()
    pos = 0
    while pos < len(data):
        kind, low = data[pos] >> 5, data[pos] & 0x1F
        pos += 1
        if kind == 0:
            out += data[pos : pos + low + 1]
            pos += low + 1
            continue
        length = kind + 2
        if kind == 7:  # long copy: one more byte of length
            length += data[pos]
            pos += 1
        start = len(out) - ((low << 8) + data[pos] + 1)
        pos += 1
        if start < 0:
            raise ValueError("Corrupt Tuya code: copy before the start")
        for offset in range(length):  # may overlap what it is writing
            out.append(out[start + offset])
        if len(out) > 2 * MAX_PULSES:
            raise ValueError("Tuya code too long")
    return bytes(out)


def _tuya_compress(data: bytes) -> bytes:
    """Wrap data in literal runs of at most 32 bytes, without compressing."""
    chunks = (data[i : i + 32] for i in range(0, len(data), 32))
    return b"".join(bytes([len(chunk) - 1]) + chunk for chunk in chunks)


def _tuya_to_pulses(code: str) -> list:
    payload = _tuya_decompress(_b64decode(code))
    count = len(payload) - (len(payload) % 2)
    return [struct.unpack("<H", payload[i : i + 2])[0] for i in range(0, count, 2)]


def _pulses_to_tuya(pulses: list) -> str:
    payload = b"".join(struct.pack("<H", min(int(round(p)), 0xFFFF)) for p in pulses)
    return base64.b64encode(_tuya_compress(payload)).decode("ascii")


# --- Pronto ------------------------------------------------------------------


def _pronto_to_pulses(code: str) -> list:
    words = [int(x, 16) for x in re.split(r"[\s,]+", code.strip()) if x]
    if words[0] != 0:
        raise ValueError("Pronto code must start with 0000")
    if len(words) != 4 + 2 * (words[2] + words[3]):
        raise ValueError("Pronto length does not match its preamble")
    # Carrier period in microseconds.
    period = words[1] * _PRONTO_UNIT
    return [int(round(word * period)) for word in words[4:]]


def _pulses_to_pronto(pulses: list) -> str:
    # Learned-code format, sent once, on the usual 38 kHz carrier (0x006D).
    # The stored formats other than Pronto do not record the carrier.
    carrier = 0x6D
    period = carrier * _PRONTO_UNIT
    words = [min(max(int(round(p / period)), 1), 0xFFFF) for p in pulses]
    if len(words) % 2:
        words.append(0xFFFF)  # Pronto needs mark/space pairs: close with a gap
    header = [0, carrier, len(words) // 2, 0]
    return " ".join("%04X" % word for word in header + words)


# --- Raw ---------------------------------------------------------------------


def _raw_to_pulses(command) -> list:
    if isinstance(command, str):
        text = command.strip()
        values = json.loads(text) if text.startswith("[") else re.split(r"[\s,]+", text)
    else:
        values = command
    return [abs(int(round(float(v)))) for v in values if v != ""]


def _pulses_to_raw(pulses: list) -> str:
    # Signed microsecond list (ESPHome convention: mark +, space -).
    signed = [p if i % 2 == 0 else -p for i, p in enumerate(pulses)]
    return json.dumps(signed)


def is_timing_list(command) -> bool:
    """Whether a ``Raw`` command is a list of numbers.

    Some transmitters use the same label for formats of their own.
    """
    if not isinstance(command, str):
        return isinstance(command, list)
    text = command.strip()
    return text.startswith("[") or bool(re.fullmatch(r"[\d\s,+\-.]+", text))


# --- Public API --------------------------------------------------------------

_DECODERS = {
    ENC_BASE64: lambda c: _broadlink_to_pulses(_b64decode(c)),
    ENC_HEX: lambda c: _broadlink_to_pulses(binascii.unhexlify(c.replace(" ", ""))),
    ENC_PRONTO: _pronto_to_pulses,
    ENC_RAW: _raw_to_pulses,
    ENC_TUYA: _tuya_to_pulses,
}

_ENCODERS = {
    ENC_BASE64: lambda p: base64.b64encode(_pulses_to_broadlink(p)).decode("ascii"),
    ENC_HEX: lambda p: _pulses_to_broadlink(p).hex(),
    ENC_PRONTO: _pulses_to_pronto,
    ENC_RAW: _pulses_to_raw,
    ENC_TUYA: _pulses_to_tuya,
}


def _plausible_ir(pulses: list) -> bool:
    if len(pulses) < 8 or min(pulses) < 50 or max(pulses) > 0xFFFF:
        return False
    middle = sorted(pulses)[len(pulses) // 2]
    return 150 <= middle <= 3000


def effective_encoding(command, encoding: str) -> str:
    """The encoding a stored command is *really* in.

    Device files written for the Tuya blasters (controllers ``UFOR11`` and
    ``ZHA``) label their codes ``Raw`` even though each one is a Tuya base64
    string, because those controllers originally sent the text untouched.
    A numeric raw list never decodes as Tuya, and Xiaomi's own ``Raw`` text
    (a different compressed format) doesn't produce a plausible IR signal, so
    the check below tells them apart. Measured on the shipped library it
    classified every UFOR11/ZHA code as Tuya and none of the Xiaomi/MQTT ones.
    """
    if encoding == ENC_RAW and isinstance(command, str):
        if len(command) > MAX_CODE_LENGTH:
            return encoding
        if command.strip() and not is_timing_list(command):
            try:
                if _plausible_ir(_tuya_to_pulses(command)):
                    return ENC_TUYA
            except Exception:  # noqa: BLE001 - not Tuya; keep the declared encoding
                pass
    return encoding


def decode_to_pulses(command, encoding: str, *, repeats: bool = True) -> list:
    """Decode a stored command into canonical microsecond pulses.

    ``repeats`` says whether a Broadlink packet that repeats itself gives the
    signal that many times, or only once.
    """
    if isinstance(command, str) and len(command) > MAX_CODE_LENGTH:
        raise ValueError("Code too long (%d characters)" % len(command))
    encoding = effective_encoding(command, encoding)
    if encoding not in _DECODERS:
        raise ValueError("Unsupported source encoding '%s'" % encoding)
    if encoding in (ENC_BASE64, ENC_HEX) and not repeats:
        packet = (
            _b64decode(command)
            if encoding == ENC_BASE64
            else binascii.unhexlify(command.replace(" ", ""))
        )
        pulses = _broadlink_to_pulses(packet, repeats=False)
    else:
        pulses = _DECODERS[encoding](command)
    if len(pulses) > MAX_PULSES:
        raise ValueError("Signal too long (%d timings)" % len(pulses))
    if pulses and max(pulses) > MAX_PULSE:
        raise ValueError("A timing of %d microseconds is too long" % max(pulses))
    return pulses


def carrier_frequency(command, encoding: str) -> int:
    """Return the carrier of a stored command, in hertz."""
    if effective_encoding(command, encoding) != ENC_PRONTO:
        return DEFAULT_CARRIER
    period = int(re.split(r"[\s,]+", command.strip())[1], 16) * _PRONTO_UNIT
    return round(1_000_000 / period)


def encode_from_pulses(pulses: list, encoding: str):
    """Encode canonical pulses into a controller's native wire format."""
    if encoding not in _ENCODERS:
        raise ValueError("Unsupported target encoding '%s'" % encoding)
    return _ENCODERS[encoding](pulses)


def convert(command, source_encoding: str, target_encoding: str):
    """Convert a command from one encoding to another.

    ``command`` may be a single code or a list of codes; lists are converted
    element-wise. When source and target match the command is returned as-is.
    """
    if isinstance(command, list):
        return [convert(c, source_encoding, target_encoding) for c in command]
    # Decide by what the code really is, not by its label: a Tuya code
    # labelled "Raw" headed for a Tuya blaster goes out untouched (exactly as
    # the UFOR11 controller sent it before conversion existed), while the same
    # code headed for ESPHome gets turned into a microsecond list.
    source_encoding = effective_encoding(command, source_encoding)
    if source_encoding == target_encoding:
        return command
    if source_encoding in (ENC_BASE64, ENC_HEX):
        packet = (
            _b64decode(command)
            if source_encoding == ENC_BASE64
            else binascii.unhexlify(command.replace(" ", ""))
        )
        # Same Broadlink packet, different text wrapping: keep it bit for bit.
        if target_encoding == ENC_BASE64:
            return base64.b64encode(packet).decode("ascii")
        if target_encoding == ENC_HEX:
            return packet.hex()
    return encode_from_pulses(
        decode_to_pulses(command, source_encoding), target_encoding
    )
