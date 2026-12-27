"""Open Food Facts clean-room API adapter v1.0
Related repo: https://github.com/openfoodfacts/openfoodfacts-server (AGPL-3.0) — NO upstream code copied.
Original OKTIMAS adapter using public Open Food Facts API.

Commands: off check|product <barcode>|search <query>|audit [n]
"""
from __future__ import annotations
import json, os, urllib.parse, urllib.request
from pathlib import Path

VERSION="1.0.0-oktimas-cleanroom"
SOURCE_REPO="https://github.com/openfoodfacts/openfoodfacts-server"
SOURCE_LICENSE_NOTE="Upstream server is AGPL-3.0; no upstream code copied. This adapter is original OKTIMAS code."
LICENSE="MIT (this adapter)"
_DATA=Path(__file__).resolve().parent/"data"
_AUDIT=_DATA/"openfoodfacts_audit.jsonl"
_USAGE="off: check | product <barcode> | search <query> | audit [n]"
_API="https://world.openfoodfacts.org"
_UA="OKTIMAS-off/1.0 (local agent)"

def audit_path(): return Path(os.environ.get("OKTIMAS_OFF_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("off",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def _http_json(url, timeout=15):
    req=urllib.request.Request(url, headers={"User-Agent":_UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", errors="replace"))

def product(barcode:str):
    b=(barcode or "").strip()
    if not b: return {"ok":False,"error":"barcode required"}
    data=_http_json(f"{_API}/api/v2/product/{urllib.parse.quote(b)}.json")
    p=data.get("product") or {}
    item={"barcode":b,"name":p.get("product_name"),"brands":p.get("brands"),"nutriscore":p.get("nutriscore_grade"),"ingredients":p.get("ingredients_text"),"quantity":p.get("quantity"),"categories":p.get("categories")}
    _audit("product",{"barcode":b,"found":bool(p)})
    return {"ok":True,"found":bool(p),"product":item}

def search(query:str, limit:int=5):
    q=(query or "").strip()
    if not q: return {"ok":False,"error":"query required"}
    url=f"{_API}/cgi/search.pl?"+urllib.parse.urlencode({"search_terms":q,"search_simple":1,"action":"process","json":1,"page_size":max(1,min(int(limit or 5),20))})
    data=_http_json(url)
    prods=data.get("products") or []
    items=[{"barcode":p.get("code"),"name":p.get("product_name"),"brands":p.get("brands"),"nutriscore":p.get("nutriscore_grade")} for p in prods[:limit]]
    _audit("search",{"q":q,"n":len(items)})
    return {"ok":True,"query":q,"count":len(items),"items":items}

def check_view():
    return f"OPENFOODFACTS API LAYER v{VERSION} — clean-room adapter ({LICENSE}) | {SOURCE_LICENSE_NOTE}"

def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "off audit khali hai."
    return "off audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)

def handle_off_command(text:str, raw:str=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("off","openfoodfacts"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    if sub=="product":
        r=product(rest); return json.dumps(r, indent=2, ensure_ascii=False) if r.get("ok") else f"❌ {r.get('error')}"
    if sub=="search":
        r=search(rest); 
        if not r.get("ok"): return f"❌ {r.get('error')}"
        lines=[f"OFF SEARCH '{r['query']}' count={r['count']}:"]
        for it in r["items"]: lines.append(f"  - {it.get('barcode')} | {it.get('name')} | {it.get('brands')} | nutriscore={it.get('nutriscore')}")
        return "\n".join(lines)
    return f"❌ {_USAGE}"

def tool_off(op="check", barcode="", query="", limit=5):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="product": return json.dumps(product(barcode or query), ensure_ascii=False)
        if op=="search": return json.dumps(search(query or barcode, int(limit or 5)), ensure_ascii=False)
        if op=="audit": return audit_view(int(limit or 20))
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ off error: {e}"
