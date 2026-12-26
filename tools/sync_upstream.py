#!/usr/bin/env python3
"""Bring IR code files from the original SmartIR (smartHomeHub) into this fork.

The two projects add device files independently, in slightly different
formats, and sometimes under the same number for different devices. This tool
sorts every upstream file into one of these cases and only touches what is safe:

  new             a number we do not use            -> imported (with --apply)
  clash           same number, a *different* device -> imported under a free
                  number of the reserved block (8200-8499), mapping recorded
  same-differs    same device, different commands   -> only replaced if its id
                  is listed in "replace" in upstream_sync.json (reviewed by hand),
                  or if the file originally came from upstream (auto-update)
  equal           same device, same codes           -> nothing to do

Every candidate is first normalised to this fork's format (temperatureUnit,
`fan` -> `fan_only`). A climate file that is still rejected is repaired if what
is wrong is only its shape (see repair_climate). Then it must pass this fork's own validator (DeviceData) plus a
decode check of every IR code, so a file upstream accepted but SmartIR here
would reject never lands in codes/. Any file that gets overwritten is copied to
backups/<date>/ first. Re-running is idempotent: state lives in upstream_sync.json.

Usage:
    git clone https://github.com/smartHomeHub/SmartIR.git /tmp/smartir-up
    python3 tools/sync_upstream.py /tmp/smartir-up            # report only
    python3 tools/sync_upstream.py /tmp/smartir-up --apply    # import

The report is written to docs/UPSTREAM_SYNC.md.
"""

import argparse
import asyncio
import copy
import datetime
import glob
import hashlib
import importlib.util
import json
import logging
import os
import re
import shutil
import sys
import types

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
COMP = os.path.join(ROOT, "custom_components", "smartir")
# Both copies are kept identical: the component one is what gets installed,
# the root one is the repository's.
CODE_DIRS = [d for d in (os.path.join(COMP, "codes"), os.path.join(ROOT, "codes"))
             if os.path.isdir(d)]
STATE = os.path.join(ROOT, "upstream_sync.json")
REPORT = os.path.join(ROOT, "docs", "UPSTREAM_SYNC.md")
CLASSES = ["climate", "fan", "light", "media_player"]
RESERVED = range(8200, 8500)
MODE_RENAME = {"fan": "fan_only"}  # upstream name -> Home Assistant HVAC mode
CHECK = {"climate": {"hvac_modes": ["auto", "heat", "cool", "heat_cool", "fan_only", "dry"]},
         "fan": {}, "media_player": {}, "light": {}}

sys.path.insert(0, COMP)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import code_converter as cc  # noqa: E402
from ir_code_finder import iter_commands, similarity, to_pulses  # noqa: E402


# --- this fork's validator, loaded without Home Assistant --------------------

def _load_validator():
    pkg = types.ModuleType("smartir")
    pkg.__path__ = [COMP]
    sys.modules["smartir"] = pkg

    def load(name):
        spec = importlib.util.spec_from_file_location("smartir." + name,
                                                      os.path.join(COMP, name + ".py"))
        mod = importlib.util.module_from_spec(spec)
        sys.modules["smartir." + name] = mod
        spec.loader.exec_module(mod)
        return mod

    for name in ("smartir_helpers", "code_converter", "controller_const"):
        load(name)
    return load("device_data").DeviceData


class _Grab(logging.Handler):
    def __init__(self):
        super().__init__()
        self.msgs = []

    def emit(self, record):
        if record.levelno >= logging.ERROR:
            self.msgs.append(record.getMessage())


_DD = _load_validator()
_GRAB = _Grab()
_LOG = logging.getLogger("smartir.device_data")
_LOG.addHandler(_GRAB)
_LOG.setLevel(logging.ERROR)
_LOG.propagate = False


def validate(data, cls):
    """(ok, reason) using this fork's DeviceData.check_file."""
    _GRAB.msgs.clear()
    try:
        ok = asyncio.run(_DD.check_file("x.json", copy.deepcopy(data), cls, dict(CHECK[cls])))
    except Exception as e:  # noqa: BLE001 - report any validator crash as a rejection
        return False, "the validator crashed: %s" % e
    reason = _GRAB.msgs[0].split("': ", 1)[-1] if _GRAB.msgs else ""
    return bool(ok), reason


def decode_check(data):
    """(decoded, total) IR codes that decode to plausible pulses."""
    enc = data.get("commandsEncoding")
    total = good = 0
    for _, code in iter_commands(data.get("commands", {})):
        total += 1
        try:
            p = cc.decode_to_pulses(code, enc)
            if len(p) >= 4 and min(p) >= 20 and max(p) <= 2_000_000:
                good += 1
        except Exception:  # noqa: BLE001 - an undecodable code simply doesn't count
            pass
    return good, total


# --- normalisation and comparison --------------------------------------------

def normalize(data, cls):
    """Upstream format -> this fork's format."""
    data = copy.deepcopy(data)
    if cls == "climate":
        if "temperatureUnit" not in data:
            # Upstream has no unit field; ranges above ~45 can only be Fahrenheit.
            data["temperatureUnit"] = "F" if float(data.get("maxTemperature", 0)) > 45 else "C"
        data["operationModes"] = [MODE_RENAME.get(m, m) for m in data.get("operationModes", [])]
        cmds = data.get("commands", {})
        for old, new in MODE_RENAME.items():
            for prefix in ("", "off_"):
                if prefix + old in cmds and prefix + new not in cmds:
                    cmds[prefix + new] = cmds.pop(prefix + old)
        for key in ("minTemperature", "maxTemperature"):
            if isinstance(data.get(key), str):
                try:
                    data[key] = float(data[key])
                except ValueError:
                    pass
    return data


def _strip_comments(node):
    """Remove the comment keys some files carry among their commands."""
    if isinstance(node, dict):
        return {k: _strip_comments(v) for k, v in node.items()
                if not str(k).startswith(("_", "$"))}
    return node


def _repair_level(node, levels, declared, used):
    """Rebuild one branch of the commands so that every level is present.

    Returns None when nothing usable is left in the branch.
    """
    if not node:
        return None
    if not isinstance(node, dict):
        if declared["broken"](node):
            return None
        # A command given before the last level: it is the same for the rest.
        for _ in levels:
            node = {"-": node}
        return node
    level, rest = levels[0], levels[1:]
    out = {}
    for key, value in node.items():
        if level == "temperature":
            digits = re.search(r"\d+(\.\d+)?$", key)
            if key != "-" and not digits:
                continue
            key = key if key == "-" else digits.group()
            if key != "-" and not declared[level][0] <= float(key) <= declared[level][1]:
                continue
        elif key not in declared[level] and key.partition("_")[2] in declared[level]:
            key = key.partition("_")[2]  # "fan_low" -> "low"
        value = _repair_level(value, rest, declared, used)
        if value is not None:
            out[key] = value
            if key != "-":
                used[level].setdefault(key)
    return out or None


def repair_climate(data):
    """Fit a climate file that the validator rejects into this fork's format.

    No signal is changed or made up. What this fork can't express is left out:
    buttons that are not a state (light, swing step...), modes that Home
    Assistant doesn't have (ion, "I feel"...) and empty commands. For a
    temperature left out, SmartIR sends the closest one that exists.
    Returns the data and the names of what was left out.
    """
    data = copy.deepcopy(data)
    cmds = _strip_comments(data.get("commands", {}))
    known = CHECK["climate"]["hvac_modes"]
    modes = [m for m in data["operationModes"] if m in known and m in cmds]
    dropped = [m for m in list(cmds) + data["operationModes"]
               if m not in modes and m not in ("on", "off") and not m.startswith("off_")]

    levels, declared = [], {}
    for level in ("preset", "fan", "swing"):
        names = data.get(level + "Modes")
        if not names:
            continue
        # Declared, but the commands skip it (it was a separate button).
        depth = len(levels)
        nodes = [cmds[m] for m in modes]
        for _ in range(depth):
            nodes = [v for n in nodes if isinstance(n, dict) for v in n.values()]
        keys = {k for n in nodes if isinstance(n, dict) for k in n}
        if keys and not any(k in names or k.partition("_")[2] in names for k in keys):
            del data[level + "Modes"]
            dropped.append(level + "Modes")
            continue
        levels.append(level)
        declared[level] = names
    levels.append("temperature")
    used = {level: {} for level in levels}

    # The declared range, widened if cooling or heating really go further.
    temps = {float(path[-1]) for path, _ in iter_commands(
        {m: cmds[m] for m in ("cool", "heat") if m in modes})
        if re.fullmatch(r"\d+(\.\d+)?", str(path[-1]))}
    low = min(temps | {data["minTemperature"]})
    high = max(temps | {data["maxTemperature"]})
    if (low, high) != (data["minTemperature"], data["maxTemperature"]):
        data["minTemperature"], data["maxTemperature"] = low, high

    def broken(code):
        """Not a command, or Base64 text that was cut when it was copied."""
        if not isinstance(code, str) or not code:
            return True
        if data.get("commandsEncoding") != "Base64":
            return False
        try:
            cc.decode_to_pulses(code, "Base64")
        except Exception:  # noqa: BLE001
            return True
        return False

    limits = {**declared, "temperature": (low, high), "broken": broken}

    commands = {k: v for k, v in cmds.items() if k in ("on", "off") or k.startswith("off_")}
    for mode in modes:
        branch = _repair_level(cmds[mode], levels, limits, used)
        if branch is not None:
            commands[mode] = branch
    data["operationModes"] = [m for m in modes if m in commands]
    for level, names in declared.items():
        data[level + "Modes"] = ([n for n in names if n in used[level]]
                                 + [n for n in used[level] if n not in names])
    data["commands"] = commands
    return data, list(dict.fromkeys(dropped))


def prepare(raw, cls):
    """Normalise a file and, only if it is then rejected, try to repair it.

    Returns (data, names left out).
    """
    data = normalize(raw, cls)
    if cls != "climate" or validate(data, cls)[0]:
        return data, []
    try:
        fixed, dropped = repair_climate(data)
    except Exception:  # noqa: BLE001 - beyond repair, reported with the original reason
        return data, []
    return (fixed, dropped) if validate(fixed, cls)[0] else (data, [])


def _models(data):
    return {m.strip().lower() for m in (data.get("supportedModels") or []) if m.strip()}


def same_device(a, b):
    """Same manufacturer and at least one model in common.

    Comparing the whole model list is wrong: upstream often only *adds*
    models to an existing file, and treating that as a different device
    duplicated it under a new number.
    """
    if not a or not b:
        return False
    return ((a.get("manufacturer") or "").strip().lower()
            == (b.get("manufacturer") or "").strip().lower()
            and bool(_models(a) & _models(b)))


def extra_models(ours, theirs):
    """Upstream's models that our file doesn't list, in upstream's order."""
    have = _models(ours)
    return [m for m in (theirs.get("supportedModels") or [])
            if m.strip() and m.strip().lower() not in have]


def digest(data):
    return hashlib.sha1(json.dumps(data, sort_keys=True).encode()).hexdigest()[:12]


def pulse_diff(ours, theirs):
    """Compare two device files command by command at the pulse level."""
    a = dict(iter_commands(ours.get("commands", {})))
    b = dict(iter_commands(theirs.get("commands", {})))
    same = diff = 0
    for key in set(a) & set(b):
        if a[key] == b[key]:
            same += 1  # identical text, even if it is broken the same way on both sides
            continue
        try:
            pa = to_pulses(a[key], ours["commandsEncoding"])
            pb = to_pulses(b[key], theirs["commandsEncoding"])
        except Exception:  # noqa: BLE001
            diff += 1
            continue
        if similarity(pa, pb) >= 0.97:
            same += 1
        else:
            diff += 1
    return {"same": same, "diff": diff,
            "only_upstream": len(set(b) - set(a)), "only_ours": len(set(a) - set(b))}


# --- state -------------------------------------------------------------------

def load_state():
    if os.path.exists(STATE):
        with open(STATE, encoding="utf-8") as fh:
            state = json.load(fh)
    else:
        state = {}
    state.setdefault("renumbered", {})  # "climate/3500" (upstream) -> "climate/8200" (ours)
    state.setdefault("replace", [])     # reviewed: take upstream's version of these ids
    state.setdefault("skip", {})        # upstream id -> why it is left out (reviewed by hand)
    state.setdefault("proposed", {})    # our id -> where it came from (open pull requests)
    state.setdefault("imported", {})    # our id -> digest of the upstream content we wrote
    return state


def read_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:  # noqa: BLE001 - unreadable counts as absent
        return None


def ours_path(cls, num, ext="json"):
    return os.path.join(CODE_DIRS[0], cls, "%s.%s" % (num, ext))


def used_numbers():
    nums = set()
    for base in CODE_DIRS:
        for cls in CLASSES:
            for p in glob.glob(os.path.join(base, cls, "*")):
                stem = os.path.basename(p).split(".")[0]
                if stem.isdigit():
                    nums.add((cls, int(stem)))
    return nums


# --- main --------------------------------------------------------------------

def classify(upstream_codes, state):
    rows = []
    for cls in CLASSES:
        for path in sorted(glob.glob(os.path.join(upstream_codes, cls, "*.json"))):
            num = os.path.basename(path)[:-5]
            uid = "%s/%s" % (cls, num)
            raw = read_json(path)
            if raw is None:
                rows.append({"id": uid, "kind": "upstream-broken", "ok": False,
                             "why": "unreadable JSON upstream"})
                continue
            data, dropped = prepare(raw, cls)
            row = {"dropped": dropped, "id": uid, "cls": cls, "num": num, "data": data,
                   "manufacturer": data.get("manufacturer", ""),
                   "models": ", ".join(data.get("supportedModels") or [])}

            if uid in state["renumbered"]:
                target = state["renumbered"][uid]
                mine = read_json(ours_path(*target.split("/")))
                row["target"] = target
                row["kind"] = "equal" if mine and digest(mine) == digest(data) else "clash"
            else:
                mine = read_json(ours_path(cls, num))
                invalid = read_json(ours_path(cls, num, "invalid"))
                if mine is None and invalid is None:
                    row["kind"] = "new"
                    row["target"] = uid
                elif mine is None and same_device(invalid, data):
                    # This fork marked its copy .invalid; a valid upstream
                    # version of the same device repairs it in place.
                    row["kind"] = "repairs-invalid"
                    row["target"] = uid
                elif same_device(mine, data):
                    row["target"] = uid
                    if digest(mine) == digest(data):
                        row["kind"] = "equal"
                    else:
                        cmp = pulse_diff(mine, data)
                        row["cmp"] = cmp
                        if (cmp["diff"] == 0 and not cmp["only_upstream"]
                                and not cmp["only_ours"]):
                            # Same codes (maybe re-encoded / renamed modes).
                            # If upstream lists more models, add them to ours
                            # and keep everything else of ours untouched.
                            extra = extra_models(mine, data)
                            if extra:
                                merged = copy.deepcopy(mine)
                                merged["supportedModels"] = list(mine.get("supportedModels") or []) + extra
                                row["kind"] = "more-models"
                                row["data"] = merged
                                row["extra"] = extra
                            else:
                                row["kind"] = "equal"
                        else:
                            row["kind"] = "same-differs"
                else:
                    row["kind"] = "clash"   # number taken by another (or invalid) file
            if row["kind"] == "equal":
                rows.append(row)
                continue
            row["ok"], row["why"] = validate(row["data"], cls)
            row["decoded"], row["total"] = decode_check(row["data"])
            if uid in state["skip"]:
                row["ok"], row["why"] = False, state["skip"][uid]
            rows.append(row)
    return rows


def changed_here(row, state):
    """Tell if our copy of an imported file was changed afterwards.

    A repaired file must not go back to the upstream version by itself.
    """
    imported = state["imported"].get(row.get("target"))
    mine = read_json(ours_path(*row["target"].split("/"))) if imported else None
    return mine is not None and digest(mine) != imported


def plan(rows, state):
    """Decide what --apply would write."""
    taken = used_numbers()
    free = (n for n in RESERVED if not any((c, n) in taken for c in CLASSES))
    for row in rows:
        row["action"] = None
        if not row.get("ok") or row["kind"] in ("equal", "upstream-broken"):
            continue
        if changed_here(row, state):
            row["why"] = "ours was corrected after importing it"
            continue
        if row["kind"] in ("new", "repairs-invalid"):
            row["action"] = "import"
        elif row["kind"] == "more-models":
            row["action"] = "add models"
        elif row["kind"] == "clash":
            if not row.get("target"):
                try:
                    row["target"] = "%s/%d" % (row["cls"], next(free))
                except StopIteration:
                    row["why"] = "reserved block is full"
                    continue
            row["action"] = "import renumbered"
        elif row["kind"] == "same-differs":
            mine = read_json(ours_path(*row["target"].split("/")))
            came_from_upstream = (state["imported"].get(row["target"]) == digest(mine)
                                  if mine else False)
            if row["id"] in state["replace"] or came_from_upstream:
                row["action"] = "replace"


def apply(rows, state):
    stamp = datetime.date.today().isoformat()
    written = 0
    for row in rows:
        if not row.get("action"):
            continue
        cls, num = row["target"].split("/")
        for base in CODE_DIRS:
            dst = os.path.join(base, cls, num + ".json")
            if os.path.exists(dst):
                rel = os.path.relpath(dst, ROOT)
                bak = os.path.join(ROOT, "backups", stamp, rel)
                os.makedirs(os.path.dirname(bak), exist_ok=True)
                if not os.path.exists(bak):
                    shutil.copy2(dst, bak)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst, "w", encoding="utf-8") as fh:
                json.dump(row["data"], fh, indent=2, ensure_ascii=False)
                fh.write("\n")
        if row["action"] != "add models":  # that one stays our own file
            state["imported"][row["target"]] = digest(row["data"])
        if row["kind"] == "clash":
            state["renumbered"][row["id"]] = row["target"]
        written += 1
    with open(STATE, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=2, ensure_ascii=False, sort_keys=True)
        fh.write("\n")
    return written


def write_report(rows, applied, upstream_rev, state):
    def table(subset, cols):
        out = ["| " + " | ".join(c[0] for c in cols) + " |",
               "|" + "|".join("---" for _ in cols) + "|"]
        for r in subset:
            out.append("| " + " | ".join(str(c[1](r)).replace("|", "/") for c in cols) + " |")
        return "\n".join(out)

    def codes(r):
        if not r.get("total"):
            return "-"
        return "%d/%d" % (r["decoded"], r["total"])

    act = [r for r in rows if r.get("action")]
    lines = ["# Synchronisation with smartHomeHub/SmartIR", "",
             "Generated by `tools/sync_upstream.py` on %s against upstream `%s`. %s" % (
                 datetime.date.today().isoformat(), upstream_rev,
                 "**Applied.**" if applied else "Report only (without `--apply`)."),
             "", "The *codes* column shows how many IR codes decode correctly.", ""]
    title_run = "Applied in this run" if applied else "Pending (would be applied with `--apply`)"
    labels = {"import": "new", "import renumbered": "renumbered", "replace": "replaced",
              "add models": "+models"}
    if act:
        lines += ["## %s (%d)" % (title_run, len(act)), ""]
        lines += [table(act, [("action", lambda r: labels[r["action"]]),
                              ("number", lambda r: r["target"]),
                              ("upstream", lambda r: r["id"]),
                              ("manufacturer", lambda r: r["manufacturer"]),
                              ("models", lambda r: ("+ " + ", ".join(r["extra"]))[:70] if r.get("extra") else r["models"][:70]),
                              ("codes", codes)]), ""]
    else:
        lines += ["## %s" % title_run, "", "Nothing: everything that can be imported is up to date.", ""]

    # The index comes from the saved state, so it survives later report-only
    # runs: it is how you find which number an upstream device ended up under.
    origin = {v: k for k, v in state["renumbered"].items()}
    index = []
    for our_id in sorted(set(state["imported"]) - set(state["proposed"]), key=lambda x: (x.split("/")[0], int(x.split("/")[1]))):
        data = read_json(ours_path(*our_id.split("/"))) or {}
        index.append({"id": our_id, "up": origin.get(our_id, our_id),
                      "manufacturer": data.get("manufacturer", "?"),
                      "models": ", ".join(data.get("supportedModels") or []),
                      "controller": data.get("supportedController", "?")})
    if index:
        lines += ["## Index of everything brought from upstream (%d)" % len(index), "",
                  "If upstream documents a device under a different number than the one shown "
                  "here, that number was already used by another device in this fork.", ""]
        lines += [table(index, [("number here", lambda r: r["id"]),
                                ("number upstream", lambda r: "" if r["up"] == r["id"] else r["up"]),
                                ("manufacturer", lambda r: r["manufacturer"]),
                                ("models", lambda r: r["models"][:70]),
                                ("controller", lambda r: r["controller"])]), ""]

    if state["proposed"]:
        proposed = []
        for our_id, source in state["proposed"].items():
            data = read_json(ours_path(*our_id.split("/"))) or {}
            proposed.append({"id": our_id, "manufacturer": data.get("manufacturer", "?"),
                             "models": ", ".join(data.get("supportedModels") or []), **source})
        lines += ["## Taken from open pull requests (%d)" % len(proposed), "",
                  "Contributed to SmartIR but not merged there yet. They were checked here "
                  "as data; the tests on real units are the ones each author reports.", ""]
        lines += [table(proposed, [("number here", lambda r: r["id"]),
                                   ("pull request", lambda r: "[%s](https://github.com/%s/pull/%s)" % (
                                       r["pull"], *r["pull"].split("#"))),
                                   ("author", lambda r: r["author"]),
                                   ("manufacturer", lambda r: r["manufacturer"]),
                                   ("models", lambda r: r["models"][:70]),
                                   ("change", lambda r: r["change"])]), ""]

    review = [r for r in rows if r["kind"] == "same-differs" and not r.get("action") and r.get("ok")]
    if review:
        lines += ["## To review by hand (%d)" % len(review), "",
                  "Same device with different codes. To take the upstream version, add its "
                  "id to `replace` in `upstream_sync.json` and run again with `--apply`.", ""]
        lines += [table(review, [("id", lambda r: r["id"]), ("manufacturer", lambda r: r["manufacturer"]),
                                 ("equal", lambda r: r["cmp"]["same"]),
                                 ("different", lambda r: r["cmp"]["diff"]),
                                 ("only upstream", lambda r: r["cmp"]["only_upstream"]),
                                 ("only ours", lambda r: r["cmp"]["only_ours"])]), ""]

    rejected = [r for r in rows if r["kind"] != "equal" and not r.get("ok")]
    if rejected:
        lines += ["## Rejected (%d)" % len(rejected), "",
                  "They do not pass the validator of this fork, or were reviewed and left out.", ""]
        lines += [table(rejected, [("id", lambda r: r["id"]), ("kind", lambda r: r["kind"]),
                                   ("reason", lambda r: r.get("why", "")[:110])]), ""]
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("upstream", help="checkout of https://github.com/smartHomeHub/SmartIR")
    ap.add_argument("--apply", action="store_true", help="write the changes")
    args = ap.parse_args()

    upstream_codes = os.path.join(args.upstream, "codes")
    if not os.path.isdir(upstream_codes):
        upstream_codes = os.path.join(args.upstream, "custom_components", "smartir", "codes")
    if not os.path.isdir(upstream_codes):
        ap.error("cannot find the codes directory in %s" % args.upstream)
    rev = "?"
    head = os.path.join(args.upstream, ".git", "HEAD")
    if os.path.exists(head):
        import subprocess
        rev = subprocess.run(["git", "-C", args.upstream, "log", "-1", "--format=%h %ad",
                              "--date=short"], capture_output=True, text=True).stdout.strip() or "?"

    state = load_state()
    rows = classify(upstream_codes, state)
    plan(rows, state)

    counts = {}
    for r in rows:
        key = r["kind"] if r["kind"] in ("equal", "upstream-broken") else (
            "%s (%s)" % (r["kind"], "passes" if r.get("ok") else "rejected"))
        counts[key] = counts.get(key, 0) + 1
    for k in sorted(counts):
        print("  %-28s %d" % (k, counts[k]))
    actions = {}
    for r in rows:
        if r.get("action"):
            actions[r["action"]] = actions.get(r["action"], 0) + 1
    print("actions:", actions or "none")

    written = apply(rows, state) if args.apply else 0
    write_report(rows, args.apply, rev, state)
    if args.apply:
        print("wrote %d files in %s" % (written, ", ".join(os.path.relpath(d, ROOT) for d in CODE_DIRS)))
    print("report:", os.path.relpath(REPORT, ROOT))


if __name__ == "__main__":
    main()
