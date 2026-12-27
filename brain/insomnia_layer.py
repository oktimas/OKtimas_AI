"""Insomnia adapter layer v1.0
Source repo: https://github.com/Kong/insomnia (Apache-2.0). No upstream code copied.
Extends existing insomnia_integration.
Commands: insomnia check|info|plan|audit [n]
"""
from __future__ import annotations
import json, os, shutil
from pathlib import Path
VERSION="1.0.0-oktimas-adapter"; SOURCE="https://github.com/Kong/insomnia"; LICENSE="Apache-2.0"
_DATA=Path(__file__).resolve().parent/"data"; _AUDIT=_DATA/"insomnia_audit.jsonl"
_USAGE="insomnia: check | info | plan | audit [n]"
def audit_path(): return Path(os.environ.get("OKTIMAS_INSOMNIA_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("insomnia",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def info(): return {"ok":True,"name":"Insomnia","source":SOURCE,"license":LICENSE,"summary":"API client/design/testing tool (Kong).","install":"https://insomnia.rest/download"}
def plan(): return {"ok":True,"steps":["install Insomnia","create/import collection","run requests or use inso CLI"],"note":"Manual/explicit execution only."}
def check_view():
    inso=shutil.which("inso") or shutil.which("inso.cmd")
    return f"INSOMNIA LAYER v{VERSION} — {SOURCE} ({LICENSE}) | inso_cli={'yes' if inso else 'no'}"
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "insomnia audit khali hai."
    return "insomnia audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)
def handle_insomnia_command(text, raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="insomnia": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="plan": return json.dumps(plan(), indent=2, ensure_ascii=False)
    if sub=="audit":
        try:n=int((rest or '20').split()[0])
        except Exception:n=20
        return audit_view(n)
    return f"❌ {_USAGE}"
def tool_insomnia(op="check"):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="plan": return json.dumps(plan(), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ insomnia error: {e}"
