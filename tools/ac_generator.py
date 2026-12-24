"""Build a complete SmartIR climate device file from a few captured codes.

An AC remote transmits its whole state in every frame, so a device file needs
one code per mode x preset x fan x swing x temperature combination — hundreds
of captures. This module learns, per mode, which bits each setting drives (and
how the checksum is computed) and generates the remaining combinations.

Preset, fan and swing are all optional; only the levels you declare are used,
and they are nested in the order SmartIR expects:

    operation -> preset -> fan -> swing -> temperature

Nothing here is trusted blindly: `verify()` re-predicts captures that were held
out of training, and the caller is expected to refuse the result when that
check fails. Measured against the 276 real climate files shipped with SmartIR,
a failing check almost never corresponded to a correct model, while a passing
one averaged 97.3% exact regeneration.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(
    0,
    os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "custom_components", "smartir"
    ),
)
import code_converter as cc  # noqa: E402
import ac_protocol as ap  # noqa: E402

CONTROLLER_FOR_ENCODING = {
    cc.ENC_BASE64: "Broadlink",
    cc.ENC_RAW: "ESPHome",
    cc.ENC_TUYA: "UFOR11",
}

# Optional command levels, in the order SmartIR nests them.
OPTIONAL_LEVELS = ("preset", "fan", "swing")
SEP = "|"


def temp_list(tmin, tmax, precision):
    """Temperature keys, formatted the way SmartIR device files use them."""
    out = []
    t = float(tmin)
    while t <= float(tmax) + 1e-9:
        out.append(("%g" % t) if float(precision) != 1 else str(int(round(t))))
        t += float(precision)
    return out


def build_axes(temps, preset=None, fan=None, swing=None):
    """Ordered axes for the command tree; empty levels are simply skipped."""
    axes = []
    for name, values in (("preset", preset), ("fan", fan), ("swing", swing)):
        if values:
            axes.append({"name": name, "values": list(values)})
    axes.append({"name": "temperature", "values": list(temps)})
    return axes


def _prune(node):
    """Drop empty sub-trees; an empty level makes SmartIR reject the file."""
    if not isinstance(node, dict):
        return node
    out = {}
    for k, v in node.items():
        pv = _prune(v)
        if pv or isinstance(pv, str):
            out[k] = pv
    return out


def _ref_values(axes):
    """Reference operating point every sweep varies around.

    Optional levels use their *first* value (conventionally the neutral one:
    `normal`, `auto`, `on`), because remotes often restrict which combinations
    exist — e.g. a `sleep` preset that only allows automatic fan — and a
    reference on a non-existent combination cannot be captured at all.
    Temperature uses the middle of the range, which always exists.
    """
    return [ax["values"][len(ax["values"]) // 2]
            if ax["name"] == "temperature" else ax["values"][0]
            for ax in axes]


def _label(mode, axes, values):
    parts = ["%s" % mode]
    for ax, v in zip(axes, values):
        parts.append("%s %s" % ("" if ax["name"] == "temperature" else ax["name"], v)
                     if ax["name"] != "temperature" else "%s°" % v)
    return " · ".join(p.strip() for p in parts)


def capture_plan(modes, axes):
    """The captures the user must take: one axis varied at a time, per mode.

    Fan/temperature encodings often depend on the mode (many units ignore the
    fan in `dry`, or shift the temperature table in `heat`), so each mode gets
    its own sweep of every axis instead of one global set. That is
    len(modes) * (sum of axis lengths) captures rather than the full product.
    """
    plan = [{"key": "off", "mode": None, "values": None, "label": "Off"}]
    ref = _ref_values(axes)
    for m in modes:
        seen = set()
        for i, ax in enumerate(axes):
            for v in ax["values"]:
                values = list(ref)
                values[i] = v
                key = SEP.join([m] + values)
                if key in seen:
                    continue
                seen.add(key)
                plan.append({"key": key, "mode": m, "values": values,
                             "label": _label(m, axes, values)})
    return plan


def verification_plan(modes, axes, limit=6):
    """Combinations deliberately excluded from training, used to check the model.

    Each one differs from the reference in at least two axes, which is exactly
    what the additive training set never covers.
    """
    varying = [i for i, ax in enumerate(axes) if len(ax["values"]) > 1]
    if len(varying) < 2:
        return []
    ref = _ref_values(axes)
    out, seen = [], set()
    for i, m in enumerate(modes):
        values = list(ref)
        for n, ai in enumerate(varying):
            opts = [v for v in axes[ai]["values"] if v != ref[ai]]
            if opts:
                values[ai] = opts[(i + n) % len(opts)]
        key = SEP.join([m] + values)
        if key in seen:
            continue
        seen.add(key)
        out.append({"key": key, "mode": m, "values": values,
                    "label": _label(m, axes, values)})
        if len(out) >= limit:
            break
    return out


class Builder:
    """Learns one FieldModel per mode and regenerates every combination."""

    def __init__(self, modes, axes):
        self.modes = list(modes)
        self.axes = axes
        self.models = {}
        self.timing = {}
        self.notes = []

    def _split(self, key):
        parts = key.split(SEP)
        return parts[0], tuple(parts[1:])

    def train(self, captures):
        """captures: {plan_key: code_string}. Returns list of problems."""
        problems = []
        by_mode = {m: {} for m in self.modes}
        nax = len(self.axes)
        for key, code in captures.items():
            if key == "off" or not code:
                continue
            m, values = self._split(key)
            if m not in by_mode or len(values) != nax:
                continue
            try:
                frames, timing, _ = ap.decode_capture(code)
            except Exception as e:
                problems.append("%s: %s" % (key.replace(SEP, " · "), e))
                continue
            by_mode[m][values] = (frames, timing)

        ref = tuple(_ref_values(self.axes))
        for m, samples in by_mode.items():
            if not samples:
                problems.append("mode '%s': no captures" % m)
                continue
            shapes = {}
            for k, (fr, _) in samples.items():
                shapes.setdefault(ap.shape(fr), []).append(k)
            dom = max(shapes, key=lambda s: len(shapes[s]))
            dropped = [k for s, ks in shapes.items() if s != dom for k in ks]
            if dropped:
                problems.append(
                    "mode '%s': %d capture(s) with a different structure, ignored (%s)"
                    % (m, len(dropped), ", ".join(" · ".join(x) for x in dropped[:3])))
            usable = {k: v for k, v in samples.items() if ap.shape(v[0]) == dom}
            key_ref = ref if ref in usable else sorted(usable)[len(usable) // 2]
            if len(usable) < 2:
                problems.append("mode '%s': more captures are needed" % m)
                continue
            self.models[m] = ap.FieldModel({k: v[0] for k, v in usable.items()}, key_ref)
            self.timing[m] = usable[key_ref][1]
            for i, ax in enumerate(self.axes):
                if len(ax["values"]) > 1 and not self.models[m].field_pos.get(i):
                    self.notes.append(
                        "In mode '%s' the setting '%s' does not change the code "
                        "(the unit ignores it in that mode)." % (m, ax["name"]))
        return problems

    def predict_code(self, mode, values, encoding):
        model = self.models.get(mode)
        if model is None:
            return None
        bits = model.predict(tuple(values))
        if bits is None:
            return None
        return cc.encode_from_pulses(ap.render(bits, self.timing[mode]), encoding)

    def verify(self, checks):
        """checks: {plan_key: code}. Compare model prediction against reality."""
        results = []
        for key, code in checks.items():
            if not code:
                continue
            m, values = self._split(key)
            label = key.replace(SEP, " · ")
            try:
                truth, _, _ = ap.decode_capture(code)
            except Exception as e:
                results.append({"key": label, "ok": False, "detail": str(e)})
                continue
            model = self.models.get(m)
            pred = model.predict(values) if model else None
            if pred is None:
                results.append({"key": label, "ok": False,
                                "detail": "the model cannot predict this combination"})
                continue
            if ap.shape(pred) != ap.shape(truth):
                results.append({"key": label, "ok": False, "detail": "different structure"})
                continue
            diff = sum(1 for a, b in zip([x for fr in pred for x in fr],
                                         [x for fr in truth for x in fr]) if a != b)
            results.append({"key": label, "ok": diff == 0,
                            "detail": "exact" if diff == 0 else "%d bits differ" % diff})
        return results

    def _walk_values(self, idx=0, acc=(), dead=()):
        """Every combination of axis values; ``dead`` axes collapse to "-"."""
        if idx == len(self.axes):
            yield acc
            return
        values = ["-"] if idx in dead else self.axes[idx]["values"]
        for v in values:
            yield from self._walk_values(idx + 1, acc + (v,), dead)

    def build_json(self, meta, captures, encoding, extra=None):
        """Produce the SmartIR device file dict plus a coverage report.

        ``extra`` (the verification captures) are real codes too, so they are
        merged in and emitted verbatim rather than regenerated.
        """
        if extra:
            captures = dict(captures)
            for k, v in extra.items():
                if v:
                    captures.setdefault(k, v)

        commands = {}
        off = captures.get("off")
        if off:
            _, _, senc = ap.decode_capture(off)
            commands["off"] = cc.convert(off, senc, encoding)

        generated = missing = reused = 0
        collapsed = []
        for m in self.modes:
            root = {}
            model = self.models.get(m)
            # Levels the unit ignores in this mode produce identical codes for
            # every value, so emit SmartIR's single "-" wildcard key instead of
            # repeating the same code N times (this is what hand-made device
            # files do, and it keeps the file small).
            dead = set()
            if model:
                for i, ax in enumerate(self.axes):
                    if (ax["name"] in OPTIONAL_LEVELS and len(ax["values"]) > 1
                            and not model.field_pos.get(i)):
                        dead.add(i)
                        collapsed.append("%s/%s" % (m, ax["name"]))
            for values in self._walk_values(dead=dead):
                node = root
                for v in values[:-1]:
                    node = node.setdefault(v, {})
                leaf_key = values[-1]
                key = SEP.join([m] + [self.axes[i]["values"][len(self.axes[i]["values"]) // 2]
                                      if i in dead else v
                                      for i, v in enumerate(values)])
                if captures.get(key):
                    src = captures[key]
                    _, _, senc = ap.decode_capture(src)
                    node[leaf_key] = cc.convert(src, senc, encoding)
                    reused += 1
                    continue
                code = self.predict_code(m, values, encoding)
                if code is None:
                    missing += 1
                    continue
                node[leaf_key] = code
                generated += 1
            # Combinations the model could not produce leave empty branches
            # behind; SmartIR rejects an empty level, so drop them and keep the
            # tree ragged (which is what real device files look like).
            commands[m] = _prune(root)

        # A mode with no commands at all makes SmartIR reject the whole file.
        # Drop it (and stop declaring it) so the modes that *were* captured
        # still produce a usable device file.
        empty = [m for m in self.modes if not commands.get(m)]
        for m in empty:
            commands.pop(m, None)
        modes = [m for m in self.modes if m not in empty]

        device = {
            "manufacturer": meta.get("manufacturer") or "Generic",
            "supportedModels": [x.strip() for x in
                                (meta.get("models") or "Custom").split(",") if x.strip()],
            "commandsEncoding": encoding,
            "supportedController": CONTROLLER_FOR_ENCODING.get(encoding, "Broadlink"),
            "minTemperature": float(meta["tmin"]),
            "maxTemperature": float(meta["tmax"]),
            "precision": float(meta["precision"]),
            "operationModes": modes,
        }
        for ax in self.axes:
            if ax["name"] in OPTIONAL_LEVELS:
                device[ax["name"] + "Modes"] = list(ax["values"])
        device["temperatureUnit"] = meta.get("unit", "C")
        device["commands"] = commands
        notes = list(self.notes)
        if empty:
            notes.append("Modes without any capture, left out of the file: %s."
                         % ", ".join(empty))
        if collapsed:
            notes.append("Levels collapsed to '-' because they do not affect the code: %s."
                         % ", ".join(collapsed))
        report = {"generated": generated, "captured": reused, "missing": missing,
                  "notes": notes}
        return device, report
