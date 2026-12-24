#!/usr/bin/env python3
"""SmartIR AC device-file generator — local web app (standard library only).

Capture a handful of codes from your remote, and this builds the full SmartIR
climate JSON (every mode x fan x temperature combination) by learning how the
protocol encodes each setting.

Run:  python3 tools/ac_generator_web.py
"""

import json
import os
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ac_generator as gen  # noqa: E402
import code_converter as cc  # noqa: E402

PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DOMCOM-SmartIR — Air conditioner file generator</title>
<style>
 :root{color-scheme:light dark}
 *{box-sizing:border-box}
 body{font-family:-apple-system,system-ui,sans-serif;margin:0;background:Canvas;color:CanvasText}
 header{padding:16px 20px;border-bottom:1px solid rgba(128,128,128,.3)}
 h1{font-size:17px;margin:0}
 .sub{color:#888;font-size:12px;margin-top:4px}
 main{padding:16px 20px;max-width:980px}
 section{margin-bottom:22px;padding-bottom:18px;border-bottom:1px solid rgba(128,128,128,.18)}
 h2{font-size:13px;text-transform:uppercase;letter-spacing:.05em;color:#888;margin:0 0 10px}
 .row{display:flex;gap:14px;flex-wrap:wrap;align-items:end}
 .field{display:flex;flex-direction:column;gap:3px;font-size:12px}
 input,select,textarea{padding:6px 8px;border-radius:7px;font-size:13px;
   border:1px solid rgba(128,128,128,.4);background:Field;color:FieldText}
 input[type=text]{min-width:160px}
 input.num{width:80px}
 textarea{width:100%;font-family:ui-monospace,monospace;font-size:11px;height:40px}
 button{padding:8px 18px;border-radius:8px;border:0;font-size:14px;background:#2f6feb;color:#fff;cursor:pointer}
 button.sec{background:rgba(128,128,128,.25);color:CanvasText}
 button:disabled{opacity:.5;cursor:default}
 .cap{display:grid;grid-template-columns:230px 1fr;gap:10px;align-items:center;
   padding:5px 0;border-bottom:1px solid rgba(128,128,128,.12)}
 .cap label{font-size:12px}
 .modehdr{font-weight:600;font-size:12px;margin:14px 0 4px;color:#2f6feb}
 .hint{font-size:12px;color:#888;line-height:1.5}
 .ok{color:#1f9d55;font-weight:600}
 .bad{color:#d64545;font-weight:600}
 .warn{background:rgba(255,180,0,.12);border-left:3px solid #e8a33d;padding:9px 12px;
   font-size:12px;border-radius:0 6px 6px 0;margin:10px 0;line-height:1.5}
 pre{background:rgba(128,128,128,.12);padding:10px;border-radius:8px;overflow:auto;
   max-height:260px;font-size:11px}
 .pill{font-size:11px;padding:1px 7px;border-radius:20px;background:rgba(128,128,128,.2)}
 .field .pill{align-self:flex-start}
 #status{font-size:12px;color:#888;margin:8px 0;min-height:18px}
</style></head><body>
<header><h1>DOMCOM-SmartIR — Air conditioner file generator</h1>
<div class="sub">Capture a few codes and generate the complete JSON with every combination.</div></header>
<main>

<section>
<h2>1 · Unit parameters</h2>
<div class="row">
  <label class="field">Manufacturer<input type="text" id="man" placeholder="Midea"></label>
  <label class="field">Models (comma separated)<input type="text" id="models" placeholder="MSA-12"></label>
  <label class="field">Min. temp<input class="num" type="number" id="tmin" value="16"></label>
  <label class="field">Max. temp<input class="num" type="number" id="tmax" value="30"></label>
  <label class="field">Precision
    <select id="prec"><option>1</option><option>0.5</option></select></label>
  <label class="field">Unit
    <select id="unit"><option>C</option><option>F</option></select></label>
</div>
<div class="row" style="margin-top:10px">
  <label class="field" style="flex:1">Modes (comma separated)
    <input type="text" id="modes" value="cool,heat" style="width:100%"></label>
  <label class="field" style="flex:1">Fan speeds (comma separated)
    <input type="text" id="fans" value="auto,low,mid,high" style="width:100%"></label>
</div>
<div class="row" style="margin-top:10px">
  <label class="field" style="flex:1">Preset <span class="pill">optional</span>
    <input type="text" id="presets" placeholder="e.g. normal,sleep — empty = not used" style="width:100%"></label>
  <label class="field" style="flex:1">Swing <span class="pill">optional</span>
    <input type="text" id="swings" placeholder="e.g. on,off — empty = not used" style="width:100%"></label>
</div>
<div class="hint" style="margin-top:6px">Leave preset and swing <b>empty</b> if your remote does not have them: each
level you add multiplies the combinations (and the captures needed).</div>
<div class="row" style="margin-top:10px">
  <label class="field">Output format
    <select id="enc">
      <option value="Base64">Broadlink (Base64)</option>
      <option value="Tuya">Tuya / UFO-R11 (ZS06)</option>
      <option value="Raw">ESPHome (Raw)</option>
    </select></label>
  <button id="planBtn">Make the capture plan</button>
</div>
<div class="hint" style="margin-top:8px">Include <b>only</b> the modes your remote really has.
If a mode (e.g. <i>dry</i>) ignores the fan or the temperature, the generator detects it and tells you.</div>
</section>

<section id="planSec" style="display:none">
<h2>2 · Captures needed</h2>
<div class="hint" id="planInfo"></div>
<div id="plan"></div>
</section>

<section id="verSec" style="display:none">
<h2>3 · Verification captures</h2>
<div class="hint">These are <b>not</b> used to learn: they check that what was generated is
correct. Without them there is no guarantee. They are also included as captured in the final file.</div>
<div id="ver"></div>
<div class="row" style="margin-top:12px"><button id="buildBtn">Verify and generate JSON</button></div>
<div id="status"></div>
</section>

<section id="outSec" style="display:none">
<h2>4 · Result</h2>
<div id="result"></div>
<div class="row" style="margin-top:10px">
  <button id="dlBtn" class="sec">Download JSON</button>
  <label class="field">Save as<input class="num" type="text" id="devcode" value="9000" style="width:90px"></label>
</div>
<pre id="jsonOut"></pre>
</section>

</main>
<script>
const $=s=>document.querySelector(s);
const esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
let PLAN=[],VPLAN=[],DEVICE=null;
const list=s=>s.split(',').map(x=>x.trim()).filter(Boolean);
function meta(){return{manufacturer:$('#man').value,models:$('#models').value,
  tmin:$('#tmin').value,tmax:$('#tmax').value,precision:$('#prec').value,unit:$('#unit').value,
  modes:list($('#modes').value),fans:list($('#fans').value),
  presets:list($('#presets').value),swings:list($('#swings').value),
  encoding:$('#enc').value};}

function renderCaps(el,items,prefix){
  let html='',lastMode=null;
  items.forEach((it,i)=>{
    if(it.mode&&it.mode!==lastMode){html+=`<div class="modehdr">mode ${esc(it.mode)}</div>`;lastMode=it.mode;}
    html+=`<div class="cap"><label>${esc(it.label)}</label>
      <textarea id="${prefix}${i}" placeholder="paste the captured code…"></textarea></div>`;
  });
  el.innerHTML=html;
}
$('#planBtn').onclick=async()=>{
  const m=meta();
  if(!m.modes.length){alert('Enter at least one mode.');return;}
  const r=await fetch('/api/plan',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify(m)});
  const d=await r.json();
  if(d.error){alert(d.error);return;}
  PLAN=d.plan;VPLAN=d.vplan;
  $('#planInfo').innerHTML=`<b>${d.plan.length}</b> captures instead of <b>${d.full}</b> combinations
     (${d.saving}% fewer). Set the remote to each state and capture the code.`;
  renderCaps($('#plan'),PLAN,'c');renderCaps($('#ver'),VPLAN,'v');
  $('#planSec').style.display='';$('#verSec').style.display=VPLAN.length?'':'none';
};
$('#buildBtn').onclick=async()=>{
  const caps={},checks={};
  PLAN.forEach((it,i)=>{const v=$('#c'+i).value.trim();if(v)caps[it.key]=v;});
  VPLAN.forEach((it,i)=>{const v=$('#v'+i).value.trim();if(v)checks[it.key]=v;});
  if(Object.keys(caps).length<3){alert('Captures are missing.');return;}
  $('#status').textContent='Analysing…';$('#buildBtn').disabled=true;
  const r=await fetch('/api/build',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({meta:meta(),captures:caps,checks:checks})});
  const d=await r.json();
  $('#buildBtn').disabled=false;$('#status').textContent='';
  if(d.error){alert(d.error);return;}
  DEVICE=d.device;
  let h='';
  if(d.verification.length){
    const ok=d.verification.filter(x=>x.ok).length;
    const all=ok===d.verification.length;
    h+=`<p>Verification: <span class="${all?'ok':'bad'}">${ok}/${d.verification.length} exact</span></p><ul class="hint">`;
    d.verification.forEach(x=>{h+=`<li>${esc(x.key.replace(/\|/g,' · '))}: <span class="${x.ok?'ok':'bad'}">${esc(x.detail)}</span></li>`;});
    h+='</ul>';
    if(!all)h+=`<div class="warn"><b>Do not trust this file yet.</b> When verification fails, the model
      almost never reproduces every combination correctly. Add captures of the mode that fails
      (above all, sweeps of temperature and fan within that mode) and generate again.</div>`;
    else h+=`<div class="warn">Verification passed. In tests against 147 real units this meant
      <b>97.3% exact combinations on average</b> (55% perfect, worst case 72%).
      Try a few combinations on the unit before relying on it.</div>`;
  } else {
    h+=`<div class="warn">Without verification captures there is no guarantee that the generated
      combinations are correct.</div>`;
  }
  h+=`<p class="hint">Commands: <span class="pill">${d.report.captured} captured</span>
      <span class="pill">${d.report.generated} generated</span>
      ${d.report.missing?`<span class="pill">${d.report.missing} not generated</span>`:''}</p>`;
  if(d.report.missing)h+=`<div class="warn"><b>${d.report.missing} combinations could not be generated.</b>
     The model never saw those values, so it does not make them up: they are left out of the file.
     This usually means some captures were left blank: fill them in and generate again. If your
     remote simply does not allow those combinations, you can leave it as is.</div>`;
  if(d.report.notes.length)h+='<ul class="hint">'+d.report.notes.map(n=>`<li>${esc(n)}</li>`).join('')+'</ul>';
  if(d.problems.length)h+='<ul class="hint">'+d.problems.map(n=>`<li class="bad">${esc(n)}</li>`).join('')+'</ul>';
  $('#result').innerHTML=h;
  $('#jsonOut').textContent=JSON.stringify(d.device,null,2).slice(0,4000)+'\n…';
  $('#outSec').style.display='';
  $('#outSec').scrollIntoView({behavior:'smooth'});
};
$('#dlBtn').onclick=()=>{
  if(!DEVICE)return;
  const blob=new Blob([JSON.stringify(DEVICE,null,4)],{type:'application/json'});
  const a=document.createElement('a');a.href=URL.createObjectURL(blob);
  a.download=($('#devcode').value||'9000')+'.json';a.click();
};
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json"):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._send(200, PAGE, "text/html")
        else:
            self._send(404, "{}")

    def do_POST(self):
        try:
            n = int(self.headers.get("Content-Length", 0))
            req = json.loads(self.rfile.read(n) or b"{}")
            if self.path == "/api/plan":
                self._send(200, json.dumps(self._plan(req)))
            elif self.path == "/api/build":
                self._send(200, json.dumps(self._build(req)))
            else:
                self._send(404, "{}")
        except Exception as e:
            self._send(200, json.dumps({"error": "%s: %s" % (type(e).__name__, e)}))

    @staticmethod
    def _axes(m):
        temps = gen.temp_list(m["tmin"], m["tmax"], float(m["precision"]))
        return gen.build_axes(temps, preset=m.get("presets"), fan=m.get("fans"),
                              swing=m.get("swings"))

    def _plan(self, m):
        axes = self._axes(m)
        modes = m["modes"]
        plan = gen.capture_plan(modes, axes)
        vplan = gen.verification_plan(modes, axes)
        full = len(modes)
        for ax in axes:
            full *= max(1, len(ax["values"]))
        ncap = len(plan) - 1  # the 'off' entry is not a combination
        return {"plan": plan, "vplan": vplan, "full": full,
                "levels": [ax["name"] for ax in axes],
                "saving": int(round(100 * (1 - ncap / full))) if full else 0}

    def _build(self, req):
        m = req["meta"]
        b = gen.Builder(m["modes"], self._axes(m))
        problems = b.train(req["captures"])
        verification = b.verify(req.get("checks") or {})
        enc = m.get("encoding", cc.ENC_BASE64)
        device, report = b.build_json(m, req["captures"], enc,
                                      extra=req.get("checks"))
        return {"device": device, "report": report, "problems": problems,
                "verification": verification}


def main():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    port = srv.server_address[1]
    url = "http://127.0.0.1:%d/" % port
    print("SmartIR generator at", url)
    print("Press Ctrl+C to quit.")
    threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nBye.")


if __name__ == "__main__":
    main()
