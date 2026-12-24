"""Finding the device files that hold a signal captured from a remote.

Signals are compared by the bits they carry, not by their timings, which
change from one capture to the next.
"""

from dataclasses import dataclass
import json
import logging

from . import library
from .code_converter import decode_to_pulses

_LOGGER = logging.getLogger(__name__)

# Shorter runs of bits are noise, or the "key held" signal of some remotes.
MINIMUM_BITS = 8

Signature = tuple[str, ...]


@dataclass(frozen=True)
class Match:
    """A device file that holds at least one of the signals."""

    file: library.DeviceFile
    # The command each signal stands for in this file; None when it is missing.
    commands: tuple[str | None, ...]
    size: int

    @property
    def hits(self) -> int:
        """Return how many of the signals the file holds."""
        return sum(command is not None for command in self.commands)


def signature(pulses: list) -> Signature | None:
    """Return the bits of each frame, or None if the signal cannot be read.

    Only signals whose spaces, short or long, carry the bits are understood.
    Nearly all the air conditioners and most of the other remotes use them.
    """
    marks = pulses[0::2]
    spaces = pulses[1::2]
    if len(spaces) < MINIMUM_BITS:
        return None
    unit = sorted(marks)[len(marks) // 2]
    header = [mark > unit * 2 for mark in marks] + [False]
    bits = [
        space
        for index, space in enumerate(spaces)
        if space <= unit * 8 and not header[index] and not header[index + 1]
    ]
    if len(bits) < MINIMUM_BITS:
        return None
    shortest, longest = min(bits), max(bits)
    if longest < shortest * 1.6:
        return None
    middle = (shortest + longest) / 2
    short = [space for space in bits if space <= middle]
    long = [space for space in bits if space > middle]
    middle = (sum(short) / len(short) + sum(long) / len(long)) / 2

    frames = []
    frame = []
    for index, space in enumerate(spaces):
        if header[index]:
            frames.append("".join(frame))
            frame = []
        elif space > unit * 8 or (header[index + 1] and space > longest * 1.5):
            frames.append("".join(frame))
            frame = []
        else:
            frame.append("1" if space > middle else "0")
    frames.append("".join(frame))
    frames = [frame for frame in frames if len(frame) >= MINIMUM_BITS]
    # A key held down repeats the whole signal.
    for period in range(1, len(frames) + 1):
        if all(frame == frames[index % period] for index, frame in enumerate(frames)):
            return tuple(frames[:period])
    return None


def _shape(bits: Signature) -> tuple[int, ...]:
    return tuple(len(frame) for frame in bits)


def _commands(node, path=()):
    """Yield the path and the code of each command."""
    if isinstance(node, dict):
        for key, value in node.items():
            yield from _commands(value, (*path, key))
    elif isinstance(node, list):
        for value in node:
            yield from _commands(value, path)
    elif node:
        yield path, node


def _read(code, encoding: str) -> Signature | None:
    try:
        return signature(decode_to_pulses(code, encoding))
    except Exception:  # noqa: BLE001 - a damaged code matches nothing
        return None


def _may_hold(data: dict, shapes: set) -> bool:
    """Whether some command of each group has the length of a signal.

    Reading a few commands per file rules most of them out at once.
    """
    for node in data["commands"].values():
        group = [code for _, code in _commands(node)]
        for code in {str(c): c for c in group[:1] + group[-1:]}.values():
            bits = _read(code, data["commandsEncoding"])
            if bits and _shape(bits) in shapes:
                return True
    return False


def search(device_type: str, signals: list[Signature]) -> list[Match]:
    """Return the device files that hold the signals, the best ones first.

    Those holding more of the signals go first, and then those with more
    commands. It reads the whole library, so it must run in the executor.
    """
    shapes = {_shape(bits) for bits in signals}
    # The keys of the other remotes differ in length, and there are few files.
    prefilter = device_type == "climate"
    matches = []
    for file in library.list_devices(device_type):
        path = library.find_device(device_type, file.code)
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if prefilter and not _may_hold(data, shapes):
                continue
            found = {}
            commands = list(_commands(data["commands"]))
            for keys, code in commands:
                bits = _read(code, data["commandsEncoding"])
                if bits in signals:
                    found.setdefault(
                        bits, " · ".join(key for key in keys if key != "-")
                    )
        except (OSError, ValueError, KeyError, AttributeError) as err:
            _LOGGER.debug("Skipping the device file '%s': %s", path, err)
            continue
        if found:
            matches.append(
                Match(file, tuple(found.get(bits) for bits in signals), len(commands))
            )
    return sorted(matches, key=lambda match: (-match.hits, -match.size))
