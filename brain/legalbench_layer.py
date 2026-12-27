"""LegalBench clean-room info adapter v1.0
Related repo: https://github.com/HazyResearch/legalbench (mixed/per-task licenses; top-level license unclear) — NO upstream code/data copied.
Original OKTIMAS adapter. Commands: legalbench check|info|plan|audit [n]
"""
from __future__ import annotations
import json, os
from pathlib import Path
VERSION="1.0.0-oktimas-cleanroom"; SOURCE_REPO="https://github.com/HazyResearch/legalbench"; LICENSE_NOTE="Upstream LegalBench has mixed/per-task licenses; no upstream code/data copied."; LICENSE="MIT (this adapter)"
_DATA=Path(__file__).resolve().parent/"data"; _AUDIT=_DATA/"legalbench_audit.jsonl"; _USAGE="legalbench: check | info | plan | audit [n]"
def audit_path(): return Path(os.environ.get("OKTIMAS_LEGALBENCH_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("legalbench",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def info(): return {"ok":True,"name":"LegalBench","source_repo":SOURCE_REPO,"license_note":LICENSE_NOTE,"summary":"Legal reasoning benchmark tasks for LLM evaluation.","note":"Use task-level licenses before copying any dataset."}
def plan(): return {"ok":True,"steps":["review task-level licenses","select permitted tasks","run evaluation harness on permitted tasks only"],"note":"No dataset copied by this adapter."}
def check_view(): return f"LEGALBENCH LAYER v{VERSION} — clean-room ({LICENSE}) | {LICENSE_NOTE}"
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    return "legalbench audit khali hai." if not rows else "legalbench audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)
def handle_legalbench_command(text, raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="legalbench": return None
    sub=parts[1].lower() if len(parts)>1 else "check"
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="plan": return json.dumps(plan(), indent=2, ensure_ascii=False)
    if sub=="audit": return audit_view(20)
    return f"❌ {_USAGE}"
def tool_legalbench(op="check"):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="plan": return json.dumps(plan(), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ legalbench error: {e}"
