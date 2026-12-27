"""Mockoon adapter layer v1.0
Source repo: https://github.com/mockoon/mockoon (MIT). No upstream code copied.
Extends existing empire_mockoon_mockoon_integration.
Commands: mockoon check|info|plan|audit [n]
"""
from __future__ import annotations
import json, os, shutil
from pathlib import Path
VERSION="1.0.0-oktimas-adapter"; SOURCE="https://github.com/mockoon/mockoon"; LICENSE="MIT"
_DATA=Path(__file__).resolve().parent/"data"; _AUDIT=_DATA/"mockoon_audit.jsonl"
_USAGE="mockoon: check | info | plan | audit [n]"
def audit_path(): return Path(os.environ.get("OKTIMAS_MOCKOON_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("mockoon",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def info(): return {"ok":True,"name":"Mockoon","source":SOURCE,"license":LICENSE,"summary":"Local mock REST API server/tool.","install":"npm install -g @mockoon/cli"}
def plan(): return {"ok":True,"steps":["install mockoon CLI or desktop","create environment JSON","run: mockoon-cli start --data env.json"],"note":"Manual/explicit execution only."}
def check_view():
    cli=shutil.which("mockoon-cli") or shutil.which("mockoon-cli.cmd")
    return f"MOCKOON LAYER v{VERSION} — {SOURCE} ({LICENSE}) | mockoon_cli={'yes' if cli else 'no'}"
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "mockoon audit khali hai."
    return "mockoon audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)
def handle_mockoon_command(text, raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="mockoon": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="plan": return json.dumps(plan(), indent=2, ensure_ascii=False)
    if sub=="audit":
        try:n=int((rest or '20').split()[0])
        except Exception:n=20
        return audit_view(n)
    return f"❌ {_USAGE}"
def tool_mockoon(op="check"):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="plan": return json.dumps(plan(), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ mockoon error: {e}"
