"""CourtListener clean-room API adapter v1.0
Related repo: https://github.com/freelawproject/courtlistener (AGPL-3.0) — NO upstream code copied.
Original OKTIMAS adapter using public CourtListener API.
Commands: courtlistener check|search <query>|info|audit [n]
"""
from __future__ import annotations
import json, os, urllib.parse, urllib.request
from pathlib import Path
VERSION="1.0.0-oktimas-cleanroom"; SOURCE_REPO="https://github.com/freelawproject/courtlistener"
LICENSE_NOTE="Upstream CourtListener is AGPL-3.0; no upstream code copied. This adapter is original."
LICENSE="MIT (this adapter)"
_DATA=Path(__file__).resolve().parent/"data"; _AUDIT=_DATA/"courtlistener_audit.jsonl"
_USAGE="courtlistener: check | search <query> | info | audit [n]"
_API="https://www.courtlistener.com/api/rest/v4"
_UA="OKTIMAS-courtlistener/1.0"
def audit_path(): return Path(os.environ.get("OKTIMAS_COURTLISTENER_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("courtlistener",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def _http_json(url, timeout=15):
    req=urllib.request.Request(url, headers={"User-Agent":_UA,"Accept":"application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r: return json.loads(r.read().decode("utf-8", errors="replace"))
def search(query:str, limit:int=5):
    q=(query or "").strip()
    if not q: return {"ok":False,"error":"query required"}
    url=f"{_API}/search/?"+urllib.parse.urlencode({"q":q,"type":"o","order_by":"score desc"})
    data=_http_json(url)
    results=data.get("results") or []
    items=[{"case":r.get("caseName"),"court":r.get("court"),"date":r.get("dateFiled"),"url":("https://www.courtlistener.com"+r.get("absolute_url","")) if r.get("absolute_url") else None} for r in results[:max(1,min(int(limit or 5),20))]]
    _audit("search",{"q":q,"n":len(items)})
    return {"ok":True,"query":q,"count":len(items),"items":items}
def info(): return {"ok":True,"source_repo":SOURCE_REPO,"license_note":LICENSE_NOTE,"api":_API}
def check_view(): return f"COURTLISTENER API LAYER v{VERSION} — clean-room ({LICENSE}) | {LICENSE_NOTE}"
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "courtlistener audit khali hai."
    return "courtlistener audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)
def handle_courtlistener_command(text, raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("courtlistener","claw"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    if sub=="search":
        r=search(rest)
        if not r.get("ok"): return f"❌ {r.get('error')}"
        lines=[f"COURTLISTENER '{r['query']}' count={r['count']}:"]
        for it in r["items"]: lines.append(f"  - {it.get('date')} {it.get('court')} | {it.get('case')} | {it.get('url')}")
        return "\n".join(lines)
    return f"❌ {_USAGE}"
def tool_courtlistener(op="check", query="", limit=5):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="search": return json.dumps(search(query, int(limit or 5)), ensure_ascii=False)
        if op=="audit": return audit_view(int(limit or 20))
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ courtlistener error: {e}"
