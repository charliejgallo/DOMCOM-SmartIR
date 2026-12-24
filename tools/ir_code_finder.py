#!/usr/bin/env python3
"""SmartIR IR code finder — GUI.

Paste a captured IR code (Broadlink or Tuya base64, a raw microsecond list, or
Pronto) and search the SmartIR `codes/` library for files that contain the same
or a very similar signal. Matching is done on a canonical microsecond-pulse
representation, so a Tuya capture matches Broadlink files (and vice versa)
regardless of how each file stores its codes.

Run:  python3 tools/ir_code_finder.py
Needs only the Python standard library (tkinter).
"""

import base64
import json
import os
import sys
import threading

sys.path.insert(
    0, os.path.join(os.path.dirname(__file__), "..", "custom_components", "smartir")
)
import code_converter as cc  # noqa: E402

# Broadlink RF/IR packet type markers (first decoded byte).
_BROADLINK_HEADERS = {0x26, 0xB2, 0xD7, 0xB0}
# Pulses above this are clamped so the Tuya uint16 gap limit doesn't hurt
# cross-format matching (a long trailing gap looks the same everywhere).
_CLAMP = 0xFFFF
DEVICE_CLASSES = ["climate", "fan", "light", "media_player"]


# --- code / matching helpers -------------------------------------------------


def detect_encoding(code):
    """Best-effort guess of the encoding of a pasted code string."""
    text = code.strip()
    if not text:
        return None
    if text[0] in "[" or any(c in text for c in " ,") and any(
        ch.isdigit() for ch in text
    ) and not _looks_base64(text):
        return cc.ENC_RAW
    # base64: distinguish Broadlink (typed header) from Tuya (compressed).
    try:
        raw = base64.b64decode(text, validate=False)
        if raw and raw[0] in _BROADLINK_HEADERS:
            return cc.ENC_BASE64
    except Exception:
        pass
    # fall back to Tuya, then Base64.
    for enc in (cc.ENC_TUYA, cc.ENC_BASE64):
        try:
            if len(to_pulses(text, enc)) >= 4:
                return enc
        except Exception:
            continue
    return None


def _looks_base64(text):
    stripped = text.replace("=", "")
    return bool(stripped) and all(
        c.isalnum() or c in "+/" for c in stripped
    ) and " " not in text


def to_pulses(code, encoding):
    """Decode a code to clamped canonical pulses; raise on failure."""
    pulses = cc.decode_to_pulses(code, encoding)
    return [min(int(p), _CLAMP) for p in pulses]


def similarity(a, b):
    """0..1 similarity between two clamped pulse lists."""
    if not a or not b:
        return 0.0
    n = min(len(a), len(b))
    longer = max(len(a), len(b))
    matches = 0
    for i in range(n):
        x, y = a[i], b[i]
        tol = max(60, 0.2 * max(x, y))
        if abs(x - y) <= tol:
            matches += 1
    return matches / longer


def iter_commands(node, path=()):
    """Yield (path_tuple, code_string) for every leaf command in a file."""
    if isinstance(node, str):
        yield path, node
    elif isinstance(node, dict):
        for key, value in node.items():
            yield from iter_commands(value, path + (str(key),))
    elif isinstance(node, list):
        for i, value in enumerate(node):
            yield from iter_commands(value, path + (str(i),))


# --- search ------------------------------------------------------------------

_file_cache = {}  # path -> (mtime, encoding, [(path_tuple, pulses), ...])


def _load_file_pulses(path):
    mtime = os.path.getmtime(path)
    cached = _file_cache.get(path)
    if cached and cached[0] == mtime:
        return cached[1], cached[2]
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except Exception:
        return None, []
    encoding = data.get("commandsEncoding")
    entries = []
    if encoding in cc.ALL_ENCODINGS:
        for cmd_path, code in iter_commands(data.get("commands", {})):
            try:
                entries.append((cmd_path, to_pulses(code, encoding), data))
            except Exception:
                continue
    _file_cache[path] = (mtime, encoding, entries)
    return encoding, entries


def search(codes_dir, query_pulses, device_class, threshold, progress=None):
    """Return match rows sorted by similarity (best first)."""
    classes = [c for c in DEVICE_CLASSES if c == device_class] or DEVICE_CLASSES
    files = []
    for cls in classes:
        cls_dir = os.path.join(codes_dir, cls)
        if os.path.isdir(cls_dir):
            for name in sorted(os.listdir(cls_dir)):
                if name.endswith(".json"):
                    files.append((cls, os.path.join(cls_dir, name)))

    results = []
    total = len(files)
    for idx, (cls, path) in enumerate(files):
        if progress:
            progress(idx + 1, total)
        encoding, entries = _load_file_pulses(path)
        best_score = 0.0
        best_path = None
        hits = 0
        data = None
        for cmd_path, pulses, fdata in entries:
            data = fdata
            score = similarity(query_pulses, pulses)
            if score >= threshold:
                hits += 1
            if score > best_score:
                best_score = score
                best_path = cmd_path
        if best_score >= threshold and data is not None:
            results.append(
                {
                    "score": best_score,
                    "file": os.path.basename(path),
                    "class": cls,
                    "manufacturer": data.get("manufacturer", ""),
                    "models": ", ".join(data.get("supportedModels", [])[:4]),
                    "models_all": ", ".join(data.get("supportedModels", [])),
                    "controller": data.get("supportedController", ""),
                    "encoding": encoding,
                    "command": " › ".join(best_path) if best_path else "",
                    "hits": hits,
                    "path": path,
                }
            )
    results.sort(key=lambda r: (r["score"], r["hits"]), reverse=True)
    return results


# --- GUI ---------------------------------------------------------------------


def default_codes_dir():
    here = os.path.dirname(os.path.abspath(__file__))
    for candidate in (
        os.path.join(here, "..", "custom_components", "smartir", "codes"),
        os.path.join(here, "..", "codes"),
    ):
        if os.path.isdir(candidate):
            return os.path.abspath(candidate)
    return os.path.abspath(os.path.join(here, ".."))


def run_gui():
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox

    root = tk.Tk()
    root.title("DOMCOM-SmartIR — IR code finder")
    root.geometry("1024x640")

    codes_dir = tk.StringVar(value=default_codes_dir())

    # --- top: code input
    frm = ttk.Frame(root, padding=10)
    frm.pack(fill="both", expand=True)

    ttk.Label(frm, text="Captured IR code (Broadlink / Tuya / Raw / Pronto):").pack(
        anchor="w"
    )
    txt = tk.Text(frm, height=4, wrap="char")
    txt.pack(fill="x", pady=(2, 8))

    # --- controls row
    ctl = ttk.Frame(frm)
    ctl.pack(fill="x")

    ttk.Label(ctl, text="Class:").pack(side="left")
    class_var = tk.StringVar(value="All")
    class_cb = ttk.Combobox(
        ctl,
        textvariable=class_var,
        values=["All"] + DEVICE_CLASSES,
        width=14,
        state="readonly",
    )
    class_cb.pack(side="left", padx=(4, 12))

    ttk.Label(ctl, text="Format:").pack(side="left")
    enc_var = tk.StringVar(value="Auto")
    enc_cb = ttk.Combobox(
        ctl,
        textvariable=enc_var,
        values=["Auto"] + cc.ALL_ENCODINGS,
        width=10,
        state="readonly",
    )
    enc_cb.pack(side="left", padx=(4, 12))

    ttk.Label(ctl, text="Min. similarity:").pack(side="left")
    thr_var = tk.StringVar(value="85%")
    thr_cb = ttk.Combobox(
        ctl,
        textvariable=thr_var,
        values=["100%", "95%", "90%", "85%", "75%", "60%"],
        width=6,
        state="readonly",
    )
    thr_cb.pack(side="left", padx=(4, 12))

    search_btn = ttk.Button(ctl, text="Search")
    search_btn.pack(side="left", padx=(4, 0))

    # --- results table
    cols = ("score", "file", "class", "manufacturer", "models", "encoding", "command", "hits")
    headings = {
        "score": "Similarity",
        "file": "File",
        "class": "Class",
        "manufacturer": "Manufacturer",
        "models": "Models",
        "encoding": "Format",
        "command": "Command",
        "hits": "Hits",
    }
    widths = {
        "score": 70,
        "file": 80,
        "class": 90,
        "manufacturer": 110,
        "models": 200,
        "encoding": 70,
        "command": 220,
        "hits": 55,
    }
    tree = ttk.Treeview(frm, columns=cols, show="headings", height=18)
    for c in cols:
        tree.heading(c, text=headings[c])
        tree.column(c, width=widths[c], anchor="w")
    tree.pack(fill="both", expand=True, pady=(10, 4))
    row_paths = {}

    status = ttk.Label(frm, text="", anchor="w")
    status.pack(fill="x")

    # --- footer: codes dir
    foot = ttk.Frame(frm)
    foot.pack(fill="x", pady=(6, 0))
    ttk.Label(foot, text="Codes directory:").pack(side="left")
    ttk.Label(foot, textvariable=codes_dir, foreground="#666").pack(
        side="left", padx=(4, 8)
    )

    def pick_dir():
        d = filedialog.askdirectory(initialdir=codes_dir.get())
        if d:
            codes_dir.set(d)

    ttk.Button(foot, text="Change…", command=pick_dir).pack(side="right")

    def set_status(msg):
        status.config(text=msg)
        root.update_idletasks()

    def do_search():
        code = txt.get("1.0", "end").strip()
        if not code:
            messagebox.showinfo("Search", "Paste an IR code first.")
            return
        encoding = enc_var.get()
        if encoding == "Auto":
            encoding = detect_encoding(code)
            if not encoding:
                messagebox.showerror(
                    "Format", "Could not detect the format. Choose it by hand."
                )
                return
        try:
            query = to_pulses(code, encoding)
        except Exception as e:
            messagebox.showerror("Decoding", "Could not decode as %s:\n%s" % (encoding, e))
            return
        if len(query) < 4:
            messagebox.showerror("Decoding", "The decoded code is too short.")
            return

        cls = class_var.get()
        cls = None if cls == "All" else cls
        threshold = int(thr_var.get().rstrip("%")) / 100.0

        for i in tree.get_children():
            tree.delete(i)
        row_paths.clear()
        search_btn.config(state="disabled")
        set_status("Detected %s · %d pulses · searching…" % (encoding, len(query)))

        def worker():
            def prog(done, total):
                if done % 20 == 0 or done == total:
                    set_status("Searching… %d/%d files" % (done, total))

            try:
                results = search(codes_dir.get(), query, cls, threshold, prog)
            except Exception as e:
                root.after(0, lambda e=e: messagebox.showerror("Error", str(e)))
                root.after(0, lambda: search_btn.config(state="normal"))
                return

            def show():
                for r in results[:300]:
                    iid = tree.insert(
                        "",
                        "end",
                        values=(
                            "%.0f%%" % (r["score"] * 100),
                            r["file"],
                            r["class"],
                            r["manufacturer"],
                            r["models"],
                            r["encoding"],
                            r["command"],
                            r["hits"],
                        ),
                    )
                    row_paths[iid] = r["path"]
                exact = sum(1 for r in results if r["score"] >= 0.999)
                set_status(
                    "%d matches (≥%d%%) · %d exact. %s"
                    % (
                        len(results),
                        int(threshold * 100),
                        exact,
                        "Double click shows the details." if results else "No results.",
                    )
                )
                search_btn.config(state="normal")

            root.after(0, show)

        threading.Thread(target=worker, daemon=True).start()

    def open_selected(_event=None):
        sel = tree.selection()
        if not sel:
            return
        path = row_paths.get(sel[0])
        if path and os.path.exists(path):
            try:
                with open(path, encoding="utf-8") as fh:
                    data = json.load(fh)
                info = "File: %s\nManufacturer: %s\nModels: %s\nController: %s\nEncoding: %s" % (
                    os.path.basename(path),
                    data.get("manufacturer"),
                    ", ".join(data.get("supportedModels", [])),
                    data.get("supportedController"),
                    data.get("commandsEncoding"),
                )
                messagebox.showinfo("Details", info)
            except Exception as e:
                messagebox.showerror("Error", str(e))

    search_btn.config(command=do_search)
    tree.bind("<Double-1>", open_selected)
    txt.bind("<Control-Return>", lambda e: do_search())

    root.mainloop()


if __name__ == "__main__":
    run_gui()
