"""RC5 and RC6, the codings of Philips, Sky and other remotes.

Their signals are made of steps of the same length, each one on or off, and
have a bit, the toggle, that changes with every press. With it the device
tells a key pressed twice from one held down.
"""

from __future__ import annotations

from . import code_converter as cc

RC5, RC6 = "rc5", "rc6"
_STEPS = {RC5: 889, RC6: 444}  # microseconds
# The two halves of the toggle, for 0 and 1. In RC6 they are twice as long.
_TOGGLE = {RC5: ("10", "01"), RC6: ("0011", "1100")}
# Where it is. RC5 starts with a space that cannot be seen.
_PLACE = {RC5: slice(3, 5), RC6: slice(16, 20)}


def to_steps(pulses: list, step: float, excess: float, gap: float) -> list:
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


def _halves(steps: str) -> list:
    steps += "0" * (len(steps) % 2)
    return [steps[index : index + 2] for index in range(0, len(steps), 2)]


def _changes(pairs: list) -> bool:
    """Whether every bit has a change in the middle."""
    return not {"00", "11"} & set(pairs)


def _content(name: str, steps: str) -> str | None:
    """Return a frame without its toggle, or None if it is not a whole one."""
    if name == RC5:
        pairs = _halves("0" + steps)
        if len(pairs) in (14, 20) and _changes(pairs):
            return "".join(pairs[:2] + pairs[3:])
    elif steps.startswith("11111100") and steps[_PLACE[RC6]] in _TOGGLE[RC6]:
        # A bit of start, three of mode, the toggle and the data.
        pairs = _halves(steps[8:16]) + _halves(steps[20:])
        if _changes(pairs):
            return "".join(pairs)
    return None


def _read(pulses: list) -> tuple[str, float, list] | None:
    """Return the coding, how much longer the marks are, and the frames."""
    marks = sorted(pulses[0::2])
    for name, step in _STEPS.items():
        # RC6 starts with a mark of six steps; in RC5 none has more than two.
        if name == RC5 and (not marks or marks[-1] > step * 2.5):
            continue
        if name == RC6 and not any(step * 5.4 < mark < step * 6.6 for mark in marks):
            continue
        excess = sorted(mark - step * max(1, round(mark / step)) for mark in marks)
        excess = excess[len(marks) // 2]
        if abs(excess) > step * 0.25:
            continue
        frames = to_steps(pulses, step, excess, step * 8)
        if any(_content(name, steps) for steps in frames):
            return name, excess, frames
    return None


def contents(pulses: list) -> tuple[str, list] | None:
    """Return the coding and what each whole frame says, without the toggle."""
    if (found := _read(pulses)) is None:
        return None
    name, _, frames = found
    return name, [bits for steps in frames if (bits := _content(name, steps))]


def with_toggle(pulses: list, value: int) -> list | None:
    """Return the signal with that toggle.

    Return None if it already has it, or is of another kind.
    """
    if (found := _read(pulses)) is None:
        return None
    name, excess, frames = found
    step, place = _STEPS[name], _PLACE[name]
    other = _TOGGLE[name][1 - value]
    if not any(steps[place] == other for steps in frames):
        return None
    gaps = [space for space in pulses[1::2] if space > step * 8]
    result = []
    for index, steps in enumerate(frames):
        if steps[place] == other:
            steps = steps[: place.start] + _TOGGLE[name][value] + steps[place.stop :]
        steps = steps.rstrip("0")
        last = ""
        for state in steps:
            if state == last:
                result[-1] += step
            else:
                result.append(step + (excess if state == "1" else -excess))
                last = state
        if index < len(gaps):
            result.append(gaps[index])
    return result


def alternate(command, encoding: str, value: int):
    """Return a stored command with that toggle.

    Only RC5 and RC6 commands change, and only in the formats that can be
    written back without losing anything; the rest are returned untouched.
    """
    encoding = cc.effective_encoding(command, encoding)
    if encoding not in (cc.ENC_BASE64, cc.ENC_HEX, cc.ENC_TUYA):
        return command
    try:
        pulses = with_toggle(
            cc.decode_to_pulses(command, encoding, repeats=False), value
        )
        if pulses is None:
            return command
        if encoding == cc.ENC_TUYA:
            return cc.encode_from_pulses([round(pulse) for pulse in pulses], encoding)
        packet = bytes.fromhex(cc.convert(command, encoding, cc.ENC_HEX))
        changed = bytearray.fromhex(cc.encode_from_pulses(pulses, cc.ENC_HEX))
    except Exception:  # noqa: BLE001 - a damaged code is reported when sent
        return command
    changed[1] = packet[1]  # how many times the packet repeats itself
    return cc.convert(changed.hex(), cc.ENC_HEX, encoding)
