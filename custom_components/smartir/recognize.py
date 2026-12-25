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

    Remotes carry the bits in the length of the spaces (nearly all the air
    conditioners and most of the rest), in the length of the marks (Sony, some
    fans) or in the changes between marks and spaces (Philips, Sky).
    """
    marks = pulses[0::2]
    if len(marks) < MINIMUM_BITS:
        return None
    if bits := _philips(pulses):
        return bits
    shortest = sorted(marks)[len(marks) // 10]
    gap = shortest * 8
    # The first mark of a frame may be a header, so it says nothing.
    inner = [
        mark
        for index, mark in enumerate(marks)
        if index and pulses[index * 2 - 1] <= gap and mark <= shortest * 5
    ]
    spaces = [space for space in pulses[1::2] if space <= gap]
    limit = _two_sizes(inner)
    if limit is not None and _two_sizes(spaces) is not None:
        # The spaces carry bits. Do the marks too, or are a few just odd?
        long = sum(mark > limit for mark in inner)
        if min(long, len(inner) - long) < len(inner) * 0.1:
            limit = None
    if limit is None:
        return _by_levels(pulses, spaces, gap) or _by_spaces(pulses)
    header = 1.6 * _mean([mark for mark in inner if mark > limit])
    pairs = [
        (mark > limit, space)
        for mark, space in zip(marks, pulses[1::2], strict=False)
        if mark <= header and space <= gap
    ]
    space_limit = _two_sizes([space for _, space in pairs])
    if space_limit is not None:
        # In some remotes each space completes its mark: it adds nothing.
        completes = sum(long != (space > space_limit) for long, space in pairs)
        if completes < len(pairs) * 0.9:
            return _by_changes(pulses, limit, space_limit, gap)
    return _by_marks(pulses, limit, header, gap)


def _mean(durations: list) -> float:
    return sum(durations) / len(durations)


def _two_sizes(durations: list) -> float | None:
    """Return the limit between short and long, or None if all are alike.

    A few odd ones, such as those of a header or a bad capture, do not count.
    """
    ordered = sorted(durations)
    few = max(1, len(ordered) // 20)
    widest = limit = None
    for cut in range(few, len(ordered) - few + 1):
        short, long = ordered[:cut], ordered[cut:]
        if not long or long[0] < short[-1] * 1.25:
            continue
        if _mean(long) < _mean(short) * 1.6:
            continue
        if widest is None or long[0] - short[-1] > widest:
            widest = long[0] - short[-1]
            limit = (long[0] + short[-1]) / 2
    return limit


def _frames(frames: list, kind: str) -> Signature | None:
    """Return the frames of a signal without those that a held key repeats.

    A capture may start or end halfway, or have a frame with an error, so a
    frame that appears more than all the others together stands for them.
    """
    frames = [frame for frame in frames if len(frame) >= MINIMUM_BITS]
    if not frames:
        return None
    best = max(frames, key=frames.count)
    if frames.count(best) * 2 > len(frames):
        frames = [best]
    whole = [
        frame
        for frame in frames
        if not any(
            len(other) > len(frame)
            and (other.startswith(frame) or other.endswith(frame))
            for other in frames
        )
    ]
    return tuple(f"{kind} {frame}" for frame in _once(whole))


def _once(frames: list) -> Signature:
    """Leave out the repetitions: a key held down repeats the whole signal."""
    for period in range(1, len(frames)):
        if all(frame == frames[index % period] for index, frame in enumerate(frames)):
            return tuple(frames[:period])
    return tuple(frames)


def _by_marks(pulses: list, limit: float, header: float, gap: float):
    """Read a signal whose marks, short or long, carry the bits."""
    frames = [""]
    for index, mark in enumerate(pulses[0::2]):
        if mark <= header:
            frames[-1] += "1" if mark > limit else "0"
        elif frames[-1]:
            frames.append("")
        if pulses[index * 2 + 1 : index * 2 + 2] > [gap]:
            frames.append("")
    return _frames(frames, "marks")


def _by_levels(pulses: list, spaces: list, gap: float) -> Signature | None:
    """Read a short signal whose spaces have three or four lengths."""
    if len(spaces) > 100:
        return None
    levels = [[]]
    for space in sorted(spaces):
        if levels[-1] and space - levels[-1][-1] > max(90, levels[-1][-1] * 0.12):
            levels.append([])
        levels[-1].append(space)
    levels = [level for level in levels if len(level) > len(spaces) // 20]
    if len(levels) not in (3, 4):
        return None
    centers = [_mean(level) for level in levels]
    steps = [
        after - before for before, after in zip(centers, centers[1:], strict=False)
    ]
    # Farther apart, it is a header and not one more length.
    widest = 3.5 if len(levels) == 3 else 7
    if max(steps) > min(steps) * 2.4 or centers[-1] > centers[0] * widest:
        return None
    frames = [""]
    for space in pulses[1::2]:
        if space > gap:
            frames.append("")
        else:
            nearest = min(centers, key=lambda center: abs(center - space))
            frames[-1] += str(centers.index(nearest))
    return _frames(frames, "levels")


def _by_changes(
    pulses: list, limit: float, space_limit: float, gap: float
) -> Signature | None:
    """Read a signal made of steps of the same length, each one on or off."""
    mark = _mean([mark for mark in pulses[0::2] if mark <= limit])
    space = _mean([space for space in pulses[1::2] if space <= space_limit])
    return _frames(_steps(pulses, (mark + space) / 2, (mark - space) / 2, gap), "steps")


def _steps(pulses: list, step: float, excess: float, gap: float) -> list:
    """Split each frame in steps: 1 for a mark and 0 for a space.

    Receivers lengthen the marks and shorten the spaces by the same time.
    """
    frames = [""]
    for index, pulse in enumerate(pulses):
        if index % 2 == 0:
            frames[-1] += "1" * max(1, round((pulse - excess) / step))
        elif pulse > gap:
            frames.append("")
        else:
            frames[-1] += "0" * max(1, round((pulse + excess) / step))
    # The last space joins the pause that follows.
    return [bits.rstrip("0") for bits in frames]


def _philips(pulses: list) -> Signature | None:
    """Read RC5 and RC6, without the bit that changes with every press."""
    marks = sorted(pulses[0::2])
    for name, step in (("rc5", 889), ("rc6", 444)):
        # RC6 starts with a mark of six steps; in RC5 none has more than two.
        if name == "rc5" and marks[-1] > step * 2.5:
            continue
        if name == "rc6" and not any(step * 5.4 < mark < step * 6.6 for mark in marks):
            continue
        excess = sorted(mark - step * max(1, round(mark / step)) for mark in marks)
        excess = excess[len(marks) // 2]
        if abs(excess) > step * 0.25:
            continue
        frames = []
        for bits in _steps(pulses, step, excess, step * 8):
            if name == "rc5":
                pairs = _halves("0" + bits)  # it starts with a space
                if len(pairs) in (14, 20) and _changes(pairs):
                    frames.append("".join(pairs[:2] + pairs[3:]))
            elif bits.startswith("11111100"):
                # A bit of start, three of mode, the changing one and the data.
                mode, data = _halves(bits[8:16]), _halves(bits[20:])
                if bits[16:20] in ("1100", "0011") and _changes(mode + data):
                    frames.append("".join(mode + data))
        if frames:
            return _frames(frames, name)
    return None


def _halves(steps: str) -> list:
    steps += "0" * (len(steps) % 2)
    return [steps[index : index + 2] for index in range(0, len(steps), 2)]


def _changes(pairs: list) -> bool:
    """Whether every bit has a change in the middle."""
    return not {"00", "11"} & set(pairs)


def _by_spaces(pulses: list) -> Signature | None:
    """Read a signal whose spaces, short or long, carry the bits."""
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
    # Two or three much longer spaces are headers, if the rest still has bits.
    rest = sorted(bits)[: -max(2, len(bits) // 20)]
    if longest > rest[-1] * 1.6 and _two_sizes(rest) is not None:
        longest = rest[-1]
        bits = [space for space in bits if space <= longest]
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
    return _once(frames) if frames else None


def _shape(bits: Signature) -> tuple:
    """Return what the signals of a device have in common."""
    # Only the spaces give the same number of bits in all of them.
    return tuple(frame.split()[0] if " " in frame else len(frame) for frame in bits)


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
