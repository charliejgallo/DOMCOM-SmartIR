"""Tests of the demodulation of air conditioner frames."""

import ac_protocol as ap

BITS = [1, 0, 1, 1, 0, 0, 1, 0] * 6


def signal(gap, frames=2):
    """Build frames of BITS; without gap the header follows the last bit."""
    pulses = []
    for index in range(frames):
        pulses += [4400, 4400]
        for bit in BITS:
            pulses += [560, 1600 if bit else 540]
        if gap or index == frames - 1:
            pulses.append(560)
            if index < frames - 1:
                pulses.append(gap)
    return pulses


def test_frames_are_split_whatever_the_gap():
    for gap in (20000, 5200, 4500, 0):
        frames, timing = ap.demodulate(signal(gap))
        assert frames == [BITS, BITS], gap
        assert ap.render(frames, timing) == signal(gap)
