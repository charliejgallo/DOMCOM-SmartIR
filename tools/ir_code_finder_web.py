#!/usr/bin/env python3
"""SmartIR IR code finder — local web app (no tkinter, no dependencies).

Same idea as ir_code_finder.py but the UI is a page served on localhost and
opened in your browser, so it works on any macOS regardless of the system Tk
version. Uses only the Python standard library.

Run:  python3 tools/ir_code_finder_web.py
Then a browser tab opens at http://127.0.0.1:<port>/ .
"""

import json
import os
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ir_code_finder as finder  # noqa: E402  (reuses the search logic)

CODES_DIR = finder.default_codes_dir()

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DOMCOM-SmartIR — IR code finder</title>
<style>
  :root { color-scheme: light dark; }
  * { box-sizing: border-box; }
  body { font-family: -apple-system, system-ui, sans-serif; margin: 0;
         background: Canvas; color: CanvasText; }
  header { padding: 16px 20px; border-bottom: 1px solid rgba(128,128,128,.3); }
  h1 { font-size: 17px; margin: 0; }
  .sub { color: #888; font-size: 12px; margin-top: 4px; }
  main { padding: 16px 20px; max-width: 1200px; }
  textarea { width: 100%; height: 84px; font-family: ui-monospace, monospace;
             font-size: 12px; padding: 8px; border-radius: 8px;
             border: 1px solid rgba(128,128,128,.4); background: Field; color: FieldText; }
  .row { display: flex; gap: 14px; align-items: end; flex-wrap: wrap; margin: 12px 0; }
  .field { display: flex; flex-direction: column; gap: 3px; font-size: 12px; }
  select { padding: 6px 8px; border-radius: 7px; font-size: 13px;
           border: 1px solid rgba(128,128,128,.4); background: Field; color: FieldText; }
  button { padding: 8px 18px; border-radius: 8px; border: 0; font-size: 14px;
           background: #2f6feb; color: #fff; cursor: pointer; }
  button:disabled { opacity: .5; cursor: default; }
  #status { font-size: 12px; color: #888; min-height: 18px; margin: 6px 0; }
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th, td { text-align: left; padding: 6px 8px; border-bottom: 1px solid rgba(128,128,128,.2);
           vertical-align: top; }
  th { position: sticky; top: 0; background: Canvas; font-size: 11px;
       text-transform: uppercase; letter-spacing: .04em; color: #888; }
  tr.hit:hover { background: rgba(128,128,128,.10); cursor: pointer; }
  .score { font-variant-numeric: tabular-nums; font-weight: 600; }
  .exact { color: #1f9d55; }
  .pill { font-size: 11px; padding: 1px 7px; border-radius: 20px;
          background: rgba(128,128,128,.18); }
  .foot { color: #888; font-size: 11px; margin-top: 18px; word-break: break-all; }
  .detail { font-size: 12px; color: #aaa; padding: 2px 8px 10px 8px; }
</style>
</head>
<body>
<header>
  <h1>DOMCOM-SmartIR — IR code finder</h1>
  <div class="sub">Paste a code (Broadlink · Tuya · Raw · Pronto) and look for matches in the library.</div>
</header>
<main>
  <textarea id="code" placeholder="Paste the captured IR code here…"></textarea>
  <div class="row">
    <label class="field">Class
      <select id="cls">
        <option>All</option><option>climate</option><option>fan</option>
        <option>light</option><option>media_player</option>
      </select>
    </label>
    <label class="field">Format
      <select id="enc"><option>Auto</option><option>Base64</option>
        <option>Hex</option><option>Pronto</option><option>Raw</option><option>Tuya</option></select>
    </label>
    <label class="field">Min. similarity
      <select id="thr"><option>100%</option><option>95%</option>
        <option selected>90%</option><option>85%</option><option>75%</option><option>60%</option></select>
    </label>
    <button id="go">Search</button>
  </div>
  <div id="status"></div>
  <table>
    <thead><tr>
      <th>Sim.</th><th>File</th><th>Class</th><th>Manufacturer</th>
      <th>Models</th><th>Controller</th><th>Format</th><th>Command</th><th>Hits</th>
    </tr></thead>
    <tbody id="results"></tbody>
  </table>
  <div class="foot">Codes directory: __CODES_DIR__</div>
</main>
<script>
const $ = s => document.querySelector(s);
const esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
async function run() {
  const code = $('#code').value.trim();
  if (!code) { $('#status').textContent = 'Paste a code first.'; return; }
  $('#go').disabled = true; $('#results').innerHTML = '';
  $('#status').textContent = 'Searching…';
  try {
    const r = await fetch('/api/search', {method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({code, cls: $('#cls').value, enc: $('#enc').value, thr: $('#thr').value})});
    const data = await r.json();
    if (data.error) { $('#status').textContent = 'Error: ' + data.error; $('#go').disabled=false; return; }
    const tb = $('#results');
    data.results.forEach(x => {
      const tr = document.createElement('tr'); tr.className='hit';
      const isExact = x.score >= 99.95;
      const label = isExact ? '100%' : x.score.toFixed(1) + '%';
      tr.innerHTML = `<td class="score${isExact ? ' exact' : ''}">${label}</td>
        <td>${esc(x.file)}</td><td><span class="pill">${esc(x.cls)}</span></td>
        <td>${esc(x.manufacturer)}</td><td>${esc(x.models)}</td><td>${esc(x.controller)}</td>
        <td>${esc(x.encoding)}</td><td>${esc(x.command)}</td><td>${esc(x.hits)}</td>`;
      tr.onclick = () => {
        const next = tr.nextElementSibling;
        if (next && next.classList.contains('det')) { next.remove(); return; }
        const d = document.createElement('tr'); d.className='det';
        d.innerHTML = `<td></td><td colspan="8" class="detail">
          <b>device_code:</b> ${esc(x.file.replace('.json',''))} &nbsp;·&nbsp;
          <b>Models:</b> ${esc(x.models_all)} &nbsp;·&nbsp; <b>Path:</b> ${esc(x.path)}</td>`;
        tr.after(d);
      };
      tb.appendChild(tr);
    });
    $('#status').textContent =
      `${data.results.length} matches (≥${data.threshold}%) · ${data.exact} exact · detected ${data.encoding}, ${data.pulses} pulses.` +
      (data.results.length ? ' Click a row for details.' : '');
  } catch(e) { $('#status').textContent = 'Error: ' + e; }
  $('#go').disabled = false;
}
$('#go').onclick = run;
$('#code').addEventListener('keydown', e => { if ((e.metaKey||e.ctrlKey) && e.key==='Enter') run(); });
</script>
</body></html>"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # quiet

    def _send(self, code, body, ctype="application/json"):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._send(200, PAGE.replace("__CODES_DIR__", CODES_DIR), "text/html")
        else:
            self._send(404, "{}")

    def do_POST(self):
        if self.path != "/api/search":
            self._send(404, "{}")
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            req = json.loads(self.rfile.read(length) or b"{}")
            self._send(200, json.dumps(self._search(req)))
        except Exception as e:
            self._send(200, json.dumps({"error": str(e)}))

    def _search(self, req):
        code = (req.get("code") or "").strip()
        if not code:
            return {"error": "empty code"}
        enc = req.get("enc", "Auto")
        if enc == "Auto":
            enc = finder.detect_encoding(code)
            if not enc:
                return {"error": "could not detect the format; choose it by hand"}
        query = finder.to_pulses(code, enc)
        if len(query) < 4:
            return {"error": "the decoded code is too short (%d pulses)" % len(query)}
        cls = req.get("cls", "All")
        cls = None if cls == "All" else cls
        threshold = int(str(req.get("thr", "90%")).rstrip("%")) / 100.0
        rows = finder.search(CODES_DIR, query, cls, threshold)
        out = [
            {
                "score": r["score"] * 100,
                "file": r["file"],
                "cls": r["class"],
                "manufacturer": r["manufacturer"],
                "models": r["models"],
                "models_all": r["models_all"],
                "controller": r["controller"],
                "encoding": r["encoding"],
                "command": r["command"],
                "hits": r["hits"],
                "path": r["path"],
            }
            for r in rows[:300]
        ]
        return {
            "results": out,
            "threshold": int(threshold * 100),
            "exact": sum(1 for r in rows if r["score"] >= 0.999),
            "encoding": enc,
            "pulses": len(query),
        }


def main():
    if not os.path.isdir(CODES_DIR):
        print("Cannot find the codes directory in:", CODES_DIR)
        sys.exit(1)
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    url = "http://127.0.0.1:%d/" % port
    print("SmartIR code finder at", url)
    print("codes:", CODES_DIR)
    print("Press Ctrl+C to quit.")
    threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nBye.")


if __name__ == "__main__":
    main()
