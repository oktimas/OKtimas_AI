"""Decidim clean-room API adapter v1.0
Related repo: https://github.com/decidim/decidim (AGPL-3.0) — NO upstream code copied.
Original OKTIMAS adapter for Decidim API endpoints.
Commands: decidim check|info|plan|audit [n]
"""
from __future__ import annotations
import json, os
from pathlib import Path
VERSION="1.0.0-oktimas-cleanroom"; SOURCE_REPO="https://github.com/decidim/decidim"
LICENSE_NOTE="Upstream Decidim is AGPL-3.0; no upstream code copied."
LICENSE="MIT (this adapter)"
_DATA=Path(__file__).resolve().parent/"data"; _AUDIT=_DATA/"decidim_audit.jsonl"
_USAGE="decidim: check | info | plan | audit [n]"
def audit_path(): return Path(os.environ.get("OKTIMAS_DECIDIM_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("decidim",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def info(): return {"ok":True,"name":"Decidim","source_repo":SOURCE_REPO,"license_note":LICENSE_NOTE,"summary":"Participatory democracy platform (Ruby).","api_note":"Decidim instances expose GraphQL/REST APIs; configure base URL."}
def plan(base_url="https://example.decidim.org"): return {"ok":True,"base_url":base_url,"steps":["set Decidim instance URL","use GraphQL endpoint /api","query participatory processes/proposals"],"note":"Manual/explicit API calls only."}
def check_view(): return f"DECIDIM LAYER v{VERSION} — clean-room ({LICENSE}) | {LICENSE_NOTE}"
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "decidim audit khali hai."
    return "decidim audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)
def handle_decidim_command(text, raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="decidim": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="plan": return json.dumps(plan(rest or "https://example.decidim.org"), indent=2, ensure_ascii=False)
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    return f"❌ {_USAGE}"
def tool_decidim(op="check", base_url="https://example.decidim.org"):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="plan": return json.dumps(plan(base_url), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ decidim error: {e}"
