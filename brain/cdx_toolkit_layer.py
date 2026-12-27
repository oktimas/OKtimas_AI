"""cdx_toolkit adapter layer v1.0
Source repo: https://github.com/cocrawler/cdx_toolkit (Apache-2.0).
No upstream source code copied; OKTIMAS adapter/wrapper.
Uses optional `cdx_toolkit` package when installed, else stdlib CDX API fallback.

Commands: cdx check|iter <url> [limit]|get <url> [limit]|info|audit [n]
"""
from __future__ import annotations
import json, os, urllib.parse, urllib.request
from pathlib import Path
from typing import Any, Dict, List

VERSION="1.0.0-oktimas-adapter"
SOURCE="https://github.com/cocrawler/cdx_toolkit"
LICENSE="Apache-2.0"
_DATA=Path(__file__).resolve().parent/"data"
_AUDIT=_DATA/"cdx_toolkit_audit.jsonl"
_USAGE="cdx: check | iter <url> [limit] | get <url> [limit] | info | audit [n]"
_UA="OKTIMAS-cdx/1.0 (local agent)"
_DEFAULT_CC="https://index.commoncrawl.org/CC-MAIN-2024-10-index"  # example; user can pass source via env
def _endpoint(): return (os.environ.get("OKTIMAS_CDX_ENDPOINT") or _DEFAULT_CC).rstrip("/")

def audit_path(): return Path(os.environ.get("OKTIMAS_CDX_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("cdx",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def _pkg():
    try:
        import cdx_toolkit  # type: ignore
        return cdx_toolkit
    except Exception:
        return None

def _http_text(url:str, timeout=15)->str:
    req=urllib.request.Request(url, headers={"User-Agent":_UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="replace")

def iter_captures(url:str, limit:int=5, endpoint:str="")->Dict[str,Any]:
    u=(url or "").strip()
    if not u: return {"ok":False,"error":"url required"}
    limit=max(1, min(int(limit or 5), 50))
    ep=(endpoint or _endpoint()).rstrip("/")
    pkg=_pkg()
    if pkg:
        try:
            cdx=pkg.CDXFetcher(source=ep)
            rows=[]
            for obj in cdx.iter(u, limit=limit):
                rows.append({"url":obj.get("url"),"timestamp":obj.get("timestamp"),"status":obj.get("status"),"mime":obj.get("mime"),"digest":obj.get("digest")})
                if len(rows)>=limit: break
            _audit("iter",{"url":u,"n":len(rows),"backend":"pkg"})
            return {"ok":True,"url":u,"endpoint":ep,"backend":"pkg","count":len(rows),"items":rows}
        except Exception:
            pass
    q=ep+"?url="+urllib.parse.quote(u, safe=":/")+"&output=json&limit="+str(limit)
    txt=_http_text(q)
    rows=[]
    for line in txt.splitlines():
        line=line.strip()
        if not line: continue
        try:
            obj=json.loads(line)
            if isinstance(obj, dict): rows.append({"url":obj.get("url"),"timestamp":obj.get("timestamp"),"status":obj.get("status"),"mime":obj.get("mime"),"digest":obj.get("digest")})
        except Exception:
            continue
    _audit("iter",{"url":u,"n":len(rows),"backend":"api"})
    return {"ok":True,"url":u,"endpoint":ep,"backend":"api","count":len(rows),"items":rows[:limit]}

def info()->Dict[str,Any]:
    return {"ok":True,"source":SOURCE,"license":LICENSE,"endpoint":_endpoint(),"backend":"pkg:cdx_toolkit" if _pkg() else "stdlib-cdx-api"}

def check_view():
    i=info(); return f"CDX TOOLKIT LAYER v{VERSION} — {SOURCE} ({LICENSE}) | backend={i['backend']} endpoint={i['endpoint']}"

def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "cdx audit khali hai."
    return "cdx audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)

def handle_cdx_command(text:str, raw:str=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=3)
    if not parts or parts[0].lower()!="cdx": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""; rest2=parts[3] if len(parts)>3 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), ensure_ascii=False)
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    if sub in ("iter","get"):
        bits=(rest+" "+rest2).strip().split()
        if not bits: return f"❌ cdx {sub} <url> [limit]"
        url=bits[0]; lim=5
        if len(bits)>1:
            try: lim=int(bits[1])
            except Exception: lim=5
        r=iter_captures(url, lim)
        if not r.get("ok"): return f"❌ {r.get('error')}"
        lines=[f"CDX {sub.upper()} ({r['backend']}) count={r['count']} url={r['url']}"]
        for it in r["items"]: lines.append(f"  - {it.get('timestamp','')} {it.get('status','')} {it.get('mime','')} {it.get('url','')}")
        return "\n".join(lines) or "CDX: no captures"
    return f"❌ {_USAGE}"

def tool_cdx(op="check", url="", limit=5, endpoint=""):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op in ("iter","get"): return json.dumps(iter_captures(url, int(limit or 5), endpoint), ensure_ascii=False)
        if op=="audit": return audit_view(int(limit or 20))
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ cdx error: {e}"

__all__=["VERSION","SOURCE","LICENSE","iter_captures","info","check_view","handle_cdx_command","tool_cdx"]
