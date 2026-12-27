"""GDELT clean-room API adapter v1.0
Related repo: https://github.com/linwoodc3/gdeltPyR (GPL-3.0) — NO upstream code copied.
Original OKTIMAS adapter using public GDELT DOC 2.0 API endpoints.

Commands: gdelt check|doc <query>|info|audit [n]
"""
from __future__ import annotations
import json, os, urllib.parse, urllib.request
from pathlib import Path

VERSION="1.0.0-oktimas-cleanroom"
SOURCE_REPO="https://github.com/linwoodc3/gdeltPyR"
SOURCE_LICENSE_NOTE="Upstream gdeltPyR is GPL-3.0; no upstream code copied. This adapter is original OKTIMAS code."
LICENSE="MIT (this adapter)"
_DATA=Path(__file__).resolve().parent/"data"
_AUDIT=_DATA/"gdelt_audit.jsonl"
_USAGE="gdelt: check | doc <query> | info | audit [n]"
_DOC_API="https://api.gdeltproject.org/api/v2/doc/doc"
_UA="OKTIMAS-gdelt/1.0 (local agent)"

def audit_path(): return Path(os.environ.get("OKTIMAS_GDELT_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("gdelt",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def _http_json(url, timeout=15):
    req=urllib.request.Request(url, headers={"User-Agent":_UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", errors="replace"))

def doc_search(query:str, mode:str="artlist", maxrecords:int=5):
    q=(query or "").strip()
    if not q: return {"ok":False,"error":"query required"}
    params={"query":q,"mode":mode,"maxrecords":str(max(1,min(int(maxrecords or 5),25))),"format":"json"}
    url=_DOC_API+"?"+urllib.parse.urlencode(params)
    data=_http_json(url)
    arts=(data.get("articles") or []) if isinstance(data, dict) else []
    items=[{"title":a.get("title"),"url":a.get("url"),"seendate":a.get("seendate"),"domain":a.get("domain"),"sourcecountry":a.get("sourcecountry")} for a in arts[:maxrecords]]
    _audit("doc",{"n":len(items)})
    return {"ok":True,"query":q,"count":len(items),"items":items}

def info():
    return {"ok":True,"source_repo":SOURCE_REPO,"license_note":SOURCE_LICENSE_NOTE,"endpoint":_DOC_API}

def check_view():
    return f"GDELT API LAYER v{VERSION} — clean-room adapter ({LICENSE}) | {SOURCE_LICENSE_NOTE}"

def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "gdelt audit khali hai."
    return "gdelt audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)

def handle_gdelt_command(text:str, raw:str=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="gdelt": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    if sub=="doc":
        r=doc_search(rest)
        if not r.get("ok"): return f"❌ {r.get('error')}"
        lines=[f"GDELT DOC results={r['count']} query={r['query']}"]
        for it in r["items"]: lines.append(f"  - {it.get('seendate','')} {it.get('domain','')} | {it.get('title','')} | {it.get('url','')}")
        return "\n".join(lines)
    return f"❌ {_USAGE}"

def tool_gdelt(op="check", query="", maxrecords=5):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="doc": return json.dumps(doc_search(query, maxrecords=int(maxrecords or 5)), ensure_ascii=False)
        if op=="audit": return audit_view(int(maxrecords or 20))
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ gdelt error: {e}"
