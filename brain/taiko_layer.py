"""Taiko adapter layer v1.0
Source repo: https://github.com/getgauge/taiko (MIT). No upstream code copied.
Commands: taiko check|info|template <url>|plan <url>|audit [n]
"""
from __future__ import annotations
import json, os, shutil
from pathlib import Path
VERSION="1.0.0-oktimas-adapter"; SOURCE="https://github.com/getgauge/taiko"; LICENSE="MIT"
_DATA=Path(__file__).resolve().parent/"data"; _AUDIT=_DATA/"taiko_audit.jsonl"
_USAGE="taiko: check | info | template <url> | plan <url> | audit [n]"
def audit_path(): return Path(os.environ.get("OKTIMAS_TAIKO_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("taiko",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def info(): return {"ok":True,"name":"Taiko","source":SOURCE,"license":LICENSE,"summary":"Reliable browser automation by Gauge team (Node.js).","install":"npm install -g taiko"}
def template(url="https://example.com"):
    url=(url or "https://example.com").strip()
    spec=f"""const {{ openBrowser, goto, closeBrowser }} = require('taiko');
(async () => {{
  try {{
    await openBrowser();
    await goto({url!r});
  }} finally {{
    await closeBrowser();
  }}
}})();
"""
    _audit("template",{"url":url}); return {"ok":True,"url":url,"spec":spec}
def plan(url="https://example.com"): return {"ok":True,"url":url,"steps":["npm install -g taiko","write script.js","run: taiko script.js"],"note":"Manual/explicit execution only."}
def check_view():
    taiko=shutil.which("taiko") or shutil.which("taiko.cmd"); npx=shutil.which("npx") or shutil.which("npx.cmd")
    return f"TAIKO LAYER v{VERSION} — {SOURCE} ({LICENSE}) | taiko={'yes' if taiko else 'no'} npx={'yes' if npx else 'no'}"
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "taiko audit khali hai."
    return "taiko audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)
def handle_taiko_command(text, raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="taiko": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="template": return template(rest or "https://example.com")["spec"]
    if sub=="plan": return json.dumps(plan(rest or "https://example.com"), indent=2, ensure_ascii=False)
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    return f"❌ {_USAGE}"
def tool_taiko(op="check", url="https://example.com"):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="template": return json.dumps(template(url), ensure_ascii=False)
        if op=="plan": return json.dumps(plan(url), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ taiko error: {e}"
