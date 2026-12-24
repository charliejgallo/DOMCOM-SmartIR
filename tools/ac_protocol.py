"""Demodulation, modulation and field modelling for stateful AC IR frames.

Air-conditioner remotes send the *whole state* (mode + temperature + fan + …)
in every frame, which is why a device file needs one code per combination. This
module decodes captured codes into bits, learns which bits each setting drives,
and regenerates the combinations that were never captured.

The model is deliberately conservative: it recomputes checksum bytes, refuses
to guess values it has never seen, and is meant to be used together with the
verification step in ac_generator (predicting held-out captures) before its
output is trusted.
"""

import os
import statistics
import sys

sys.path.insert(
    0,
    os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "custom_components", "smartir"
    ),
)
import code_converter as cc  # noqa: E402


# --------------------------------------------------------------------------
# Demodulation / modulation
# --------------------------------------------------------------------------


class Timing:
    """Pulse timings of a captured signal, used to rebuild generated ones."""

    def __init__(self, header_mark, header_space, unit_mark, space0, space1,
                 gap, has_header):
        self.header_mark = header_mark
        self.header_space = header_space
        self.unit_mark = unit_mark
        self.space0 = space0
        self.space1 = space1
        self.gap = gap
        self.has_header = has_header

    def as_dict(self):
        return {
            "header_mark": self.header_mark, "header_space": self.header_space,
            "unit_mark": self.unit_mark, "space0": self.space0,
            "space1": self.space1, "gap": self.gap, "has_header": self.has_header,
        }


def demodulate(pulses):
    """Return (frames, Timing) where frames is a list of bit lists, or (None, None).

    Handles pulse-distance coding: a fixed mark followed by a short space (0)
    or a long space (1). Frames may be introduced by a header pair and are
    terminated by a stop mark followed by a long gap; the stop mark is not a
    data bit.
    """
    if not pulses or len(pulses) < 20:
        return None, None
    marks = pulses[0::2]
    unit = statistics.median(marks)
    if unit <= 0:
        return None, None

    def before_header(index):
        return index + 1 < len(pulses) and pulses[index + 1] > unit * 2

    longest_bit = max(
        (pulses[k] for k in range(1, len(pulses), 2)
         if pulses[k - 1] <= unit * 2 and pulses[k] <= unit * 8
         and not before_header(k)),
        default=0,
    )

    def is_gap(index):
        """Whether the space at index separates two frames.

        Some remotes leave a gap of only a few bits (Midea repeats its frame
        after about 5 ms). Others chain frames with no gap at all, so a space
        before a header is a gap only if it is longer than any bit.
        """
        space = pulses[index]
        return space > unit * 8 or (
            before_header(index) and space > longest_bit * 1.5
        )

    bit_spaces, hdr_marks, hdr_spaces, gaps = [], [], [], []
    for i in range(0, len(pulses) - 1, 2):
        mark, space = pulses[i], pulses[i + 1]
        if mark > unit * 2:
            hdr_marks.append(mark)
            hdr_spaces.append(space)
            continue
        if is_gap(i + 1):
            gaps.append(space)
            continue
        bit_spaces.append(space)
    if len(bit_spaces) < 8:
        return None, None
    lo, hi = min(bit_spaces), max(bit_spaces)
    if hi < lo * 1.6:
        return None, None  # only one space cluster: not pulse-distance coded
    thr = (lo + hi) / 2
    for _ in range(12):
        a = [s for s in bit_spaces if s <= thr]
        b = [s for s in bit_spaces if s > thr]
        if not a or not b:
            return None, None
        new = (statistics.mean(a) + statistics.mean(b)) / 2
        if abs(new - thr) < 1:
            break
        thr = new

    frames, bits = [], []
    positions, pos = [], []          # pulse index of each bit's space
    i, n = 0, len(pulses)
    while i < n:
        mark = pulses[i]
        if mark > unit * 2:            # header pair starts a frame
            if bits:
                frames.append(bits)
                positions.append(pos)
                bits, pos = [], []
            i += 2
            continue
        if i + 1 >= n:                 # trailing stop mark
            break
        space = pulses[i + 1]
        if is_gap(i + 1):           # stop mark + gap ends the frame
            frames.append(bits)
            positions.append(pos)
            bits, pos = [], []
            i += 2
            continue
        bits.append(1 if space > thr else 0)
        pos.append(i + 1)
        i += 2
    if bits:
        frames.append(bits)
        positions.append(pos)
    keep = [k for k, f in enumerate(frames) if len(f) >= 8]
    frames = [frames[k] for k in keep]
    positions = [positions[k] for k in keep]
    if not frames:
        return None, None

    zeros = [s for s in bit_spaces if s <= thr]
    ones = [s for s in bit_spaces if s > thr]
    timing = Timing(
        header_mark=int(statistics.median(hdr_marks)) if hdr_marks else 0,
        header_space=int(statistics.median(hdr_spaces)) if hdr_spaces else 0,
        unit_mark=int(unit),
        space0=int(statistics.median(zeros)),
        space1=int(statistics.median(ones)),
        gap=int(statistics.median(gaps)) if gaps else int(unit * 20),
        has_header=bool(hdr_marks),
    )
    timing.positions = positions
    timing.template = list(pulses)
    timing.template_frames = [list(f) for f in frames]
    return frames, timing


def render(frames, timing):
    """Emit pulses for ``frames`` by patching the capture they came from.

    Only the spaces that carry changed bits are rewritten, so headers,
    preambles, repeats and gaps stay byte-for-byte as captured. Falls back to
    rebuilding from scratch if no template is available.
    """
    template = getattr(timing, "template", None)
    positions = getattr(timing, "positions", None)
    if not template or not positions or len(positions) != len(frames):
        return modulate(frames, timing)
    base = getattr(timing, "template_frames", None)
    pulses = list(template)
    for fidx, bits in enumerate(frames):
        pos = positions[fidx]
        if len(pos) != len(bits):
            return modulate(frames, timing)
        ref_bits = base[fidx] if base and fidx < len(base) else None
        for k, (bit, p) in enumerate(zip(bits, pos)):
            # Leave untouched bits exactly as captured (keeps original jitter);
            # only rewrite the spaces whose value actually changed.
            if ref_bits is not None and k < len(ref_bits) and ref_bits[k] == bit:
                continue
            pulses[p] = timing.space1 if bit else timing.space0
    return pulses


def modulate(frames, timing):
    """Rebuild a raw microsecond pulse train from frames of bits."""
    pulses = []
    for idx, bits in enumerate(frames):
        if timing.has_header:
            pulses.append(timing.header_mark)
            pulses.append(timing.header_space)
        for bit in bits:
            pulses.append(timing.unit_mark)
            pulses.append(timing.space1 if bit else timing.space0)
        pulses.append(timing.unit_mark)          # stop mark
        if idx != len(frames) - 1:
            pulses.append(timing.gap)
    return pulses


# --------------------------------------------------------------------------
# Bit / byte helpers
# --------------------------------------------------------------------------


def frame_bytes(bits):
    """LSB-first byte view of one frame (trailing <8 bits excluded)."""
    out = []
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for j in range(8):
            if bits[i + j]:
                v |= 1 << j
        out.append(v)
    return out


def apply_bytes(bits, bs):
    out = list(bits)
    for i, b in enumerate(bs):
        for j in range(8):
            out[i * 8 + j] = (b >> j) & 1
    return out


def shape(frames):
    return tuple(len(f) for f in frames)


# --------------------------------------------------------------------------
# Derived-byte (checksum) inference
# --------------------------------------------------------------------------


def _xor(seq):
    x = 0
    for v in seq:
        x ^= v
    return x


def infer_rule(byte_idx, samples_bytes):
    """Find a rule producing byte_idx from other bytes, valid for every sample.

    Only bytes *before* byte_idx may be referenced (or the whole frame when
    byte_idx is last). Checksums always follow their data, and the restriction
    keeps rules acyclic — otherwise two mutually complementary bytes would each
    be declared derived from the other and neither could ever be substituted.
    """
    n = min(len(b) for b in samples_bytes)
    if byte_idx >= n:
        return None
    consts = {(bs[byte_idx] - (sum(bs[:byte_idx]) & 0xFF)) & 0xFF for bs in samples_bytes}
    if len(consts) == 1:
        return ("sum_prefix", consts.pop())
    if byte_idx == n - 1:
        consts = {(bs[byte_idx] - ((sum(bs) - bs[byte_idx]) & 0xFF)) & 0xFF
                  for bs in samples_bytes}
        if len(consts) == 1:
            return ("sum_others", consts.pop())
    for j in range(byte_idx):
        if all(bs[byte_idx] == (0xFF ^ bs[j]) for bs in samples_bytes):
            return ("comp", j)
        if all(bs[byte_idx] == bs[j] for bs in samples_bytes):
            return ("copy", j)
    consts = {bs[byte_idx] ^ _xor(bs[:byte_idx]) for bs in samples_bytes}
    if len(consts) == 1:
        return ("xor_prefix", consts.pop())
    if byte_idx == n - 1:
        consts = {bs[byte_idx] ^ _xor(bs[:byte_idx] + bs[byte_idx + 1:])
                  for bs in samples_bytes}
        if len(consts) == 1:
            return ("xor_others", consts.pop())
    return None


def eval_rule(rule, bs, byte_idx):
    kind, arg = rule
    if kind == "sum_prefix":
        return ((sum(bs[:byte_idx]) & 0xFF) + arg) & 0xFF
    if kind == "sum_others":
        return (((sum(bs) - bs[byte_idx]) & 0xFF) + arg) & 0xFF
    if kind == "comp":
        return 0xFF ^ bs[arg]
    if kind == "copy":
        return bs[arg]
    if kind == "xor_prefix":
        return _xor(bs[:byte_idx]) ^ arg
    return _xor(bs[:byte_idx] + bs[byte_idx + 1:]) ^ arg


# --------------------------------------------------------------------------
# Field-substitution model
# --------------------------------------------------------------------------


class FieldModel:
    """Learns which bit positions each field controls, within one context.

    ``samples`` maps a tuple of field values to a list of frames. Prediction
    substitutes the bits each field owns and then recomputes derived bytes.
    """

    def __init__(self, samples, ref_key):
        self.samples = {k: [list(f) for f in v] for k, v in samples.items()}
        self.ref_key = ref_key
        self.ref = self.samples[ref_key]
        self.shape = shape(self.ref)
        self.nfields = len(ref_key)
        self.field_values = {}
        self.field_pos = {}
        self.derived = {}
        self.unresolved = 0
        self._learn()

    def _learn(self):
        for key, frames in self.samples.items():
            if shape(frames) != self.shape:
                continue
            diff = [i for i in range(self.nfields) if key[i] != self.ref_key[i]]
            if len(diff) == 1:
                self.field_values[(diff[0], key[diff[0]])] = frames
        for i in range(self.nfields):
            self.field_values[(i, self.ref_key[i])] = self.ref

        for i in range(self.nfields):
            pos = set()
            for (fi, _), frames in self.field_values.items():
                if fi != i:
                    continue
                for fidx, fr in enumerate(frames):
                    for p, bit in enumerate(fr):
                        if bit != self.ref[fidx][p]:
                            pos.add((fidx, p))
            self.field_pos[i] = pos

        # A *bit* driven by two fields cannot be substituted, so the byte
        # holding it must be recomputed. Fields sharing a byte but not a bit
        # (mode nibble + temperature nibble) are fine.
        touch = {}
        for i, pos in self.field_pos.items():
            for fidx, p in pos:
                touch.setdefault((fidx, p), set()).add(i)
        ambiguous = sorted({(fidx, p // 8) for (fidx, p), fs in touch.items()
                            if len(fs) > 1})

        train = [f for f in self.samples.values() if shape(f) == self.shape]
        for fidx, bidx in ambiguous:
            col = [frame_bytes(f[fidx]) for f in train]
            if not col or bidx >= min(len(c) for c in col):
                self.unresolved += 1
                continue
            rule = infer_rule(bidx, col)
            if rule is None:
                self.unresolved += 1
            else:
                self.derived.setdefault(fidx, {})[bidx] = rule

    def known(self, field_idx):
        return sorted({v for (fi, v) in self.field_values if fi == field_idx})

    def can_predict(self, key):
        return all((i, key[i]) in self.field_values for i in range(self.nfields))

    def predict(self, key):
        if not self.can_predict(key):
            return None
        out = [list(f) for f in self.ref]
        derived_pos = set()
        for fidx, rules in self.derived.items():
            for bidx in rules:
                derived_pos.update((fidx, bidx * 8 + k) for k in range(8))
        for i in range(self.nfields):
            src = self.field_values[(i, key[i])]
            for fidx, p in self.field_pos[i]:
                if (fidx, p) not in derived_pos:
                    out[fidx][p] = src[fidx][p]
        for fidx, rules in self.derived.items():
            bs = frame_bytes(out[fidx])
            for bidx in sorted(rules):
                if bidx >= len(bs):
                    return None
                bs[bidx] = eval_rule(rules[bidx], bs, bidx)
            out[fidx] = apply_bytes(out[fidx], bs)
        return out


def decode_capture(code, encoding=None):
    """Decode a pasted code to (frames, timing, encoding)."""
    if encoding in (None, "", "Auto"):
        from ir_code_finder import detect_encoding
        encoding = detect_encoding(code)
        if not encoding:
            raise ValueError("could not detect the format of the code")
    pulses = cc.decode_to_pulses(code, encoding)
    frames, timing = demodulate(pulses)
    if not frames:
        raise ValueError("could not demodulate the code (is it from an air conditioner?)")
    return frames, timing, encoding
