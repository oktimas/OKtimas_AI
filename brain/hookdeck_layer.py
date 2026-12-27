"""Hookdeck CLI adapter layer v1.0
Source repo: https://github.com/hookdeck/hookdeck-cli (Apache-2.0).
No upstream source code copied; OKTIMAS adapter/helper.
Commands: hookdeck check|info|plan|audit [n]
"""
from __future__ import annotations
import json, os, shutil
from pathlib import Path
VERSION="1.0.0-oktimas-adapter"; SOURCE="https://github.com/hookdeck/hookdeck-cli"; LICENSE="Apache-2.0"
_DATA=Path(__file__).resolve().parent/"data"; _AUDIT=_DATA/"hookdeck_audit.jsonl"; _USAGE="hookdeck: check | info | plan | audit [n]"
def audit_path(): return Path(os.environ.get("OKTIMAS_HOOKDECK_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("hookdeck",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def info(): return {"ok":True,"name":"Hookdeck CLI","source":SOURCE,"license":LICENSE,"summary":"Webhook development/forwarding CLI (local tunnel to webhook endpoints)."}
def plan(): return {"ok":True,"steps":["install hookdeck CLI","hookdeck login","hookdeck listen <port> <source>","forward webhooks to local endpoint"],"note":"Manual/explicit execution only."}
def check_view(): return f"HOOKDECK LAYER v{VERSION} — {SOURCE} ({LICENSE}) | hookdeck={'yes' if shutil.which('hookdeck') else 'no'}"
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    return "hookdeck audit khali hai." if not rows else "hookdeck audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)
def handle_hookdeck_command(text, raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="hookdeck": return None
    sub=parts[1].lower() if len(parts)>1 else "check"
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="plan": return json.dumps(plan(), indent=2, ensure_ascii=False)
    if sub=="audit": return audit_view(20)
    return f"❌ {_USAGE}"
def tool_hookdeck(op="check"):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="plan": return json.dumps(plan(), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ hookdeck error: {e}"
