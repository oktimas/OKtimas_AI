"""Cerebrum clean-room info adapter v1.0
Related repo: https://github.com/AHHU-CS/Cerebrum (LICENSE file empty) — NO upstream code copied.
Original OKTIMAS adapter. Commands: cerebrum check|info|plan|audit [n]
"""
from __future__ import annotations
import json, os
from pathlib import Path
VERSION="1.0.0-oktimas-cleanroom"; SOURCE_REPO="https://github.com/AHHU-CS/Cerebrum"; LICENSE_NOTE="Upstream LICENSE file empty/unverified; no upstream code copied."; LICENSE="MIT (this adapter)"
_DATA=Path(__file__).resolve().parent/"data"; _AUDIT=_DATA/"cerebrum_audit.jsonl"; _USAGE="cerebrum: check | info | plan | audit [n]"
def audit_path(): return Path(os.environ.get("OKTIMAS_CEREBRUM_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("cerebrum",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def info(): return {"ok":True,"name":"Cerebrum","source_repo":SOURCE_REPO,"license_note":LICENSE_NOTE,"summary":"Agent/reasoning research repo (license unclear)."}
def plan(): return {"ok":True,"steps":["verify license with upstream before code reuse","use concepts only","implement OKTIMAS-native version if needed"],"note":"No upstream code copied."}
def check_view(): return f"CEREBRUM LAYER v{VERSION} — clean-room ({LICENSE}) | {LICENSE_NOTE}"
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    return "cerebrum audit khali hai." if not rows else "cerebrum audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)
def handle_cerebrum_command(text, raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="cerebrum": return None
    sub=parts[1].lower() if len(parts)>1 else "check"
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="plan": return json.dumps(plan(), indent=2, ensure_ascii=False)
    if sub=="audit": return audit_view(20)
    return f"❌ {_USAGE}"
def tool_cerebrum(op="check"):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="plan": return json.dumps(plan(), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ cerebrum error: {e}"
