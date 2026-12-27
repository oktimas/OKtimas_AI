"""Mealie clean-room API adapter v1.0
Related repo: https://github.com/mealie-recipes/mealie (AGPL-3.0) — NO upstream code copied.
Original OKTIMAS adapter for Mealie REST API.
Commands: mealie check|info|plan|audit [n]
"""
from __future__ import annotations
import json, os
from pathlib import Path
VERSION="1.0.0-oktimas-cleanroom"; SOURCE_REPO="https://github.com/mealie-recipes/mealie"; LICENSE_NOTE="Upstream Mealie is AGPL-3.0; no upstream code copied."; LICENSE="MIT (this adapter)"
_DATA=Path(__file__).resolve().parent/"data"; _AUDIT=_DATA/"mealie_api_audit.jsonl"; _USAGE="mealie: check | info | plan | audit [n]"
def audit_path(): return Path(os.environ.get("OKTIMAS_MEALIE_API_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("mealie",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def info(): return {"ok":True,"name":"Mealie","source_repo":SOURCE_REPO,"license_note":LICENSE_NOTE,"summary":"Self-hosted recipe manager with REST API."}
def plan(base_url="http://localhost:9000"): return {"ok":True,"base_url":base_url,"steps":["set MEALIE_URL and API token","use /api/recipes endpoints","list/get/create recipes via REST"],"note":"Manual/explicit API calls only."}
def check_view(): return f"MEALIE API LAYER v{VERSION} — clean-room ({LICENSE}) | {LICENSE_NOTE}"
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    return "mealie audit khali hai." if not rows else "mealie audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)
def handle_mealie_command(text, raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="mealie": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="plan": return json.dumps(plan(rest or "http://localhost:9000"), indent=2, ensure_ascii=False)
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    return f"❌ {_USAGE}"
def tool_mealie(op="check", base_url="http://localhost:9000"):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="plan": return json.dumps(plan(base_url), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ mealie error: {e}"
