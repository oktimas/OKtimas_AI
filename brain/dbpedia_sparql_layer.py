"""DBpedia SPARQL adapter layer v1.0 (clean-room)
Related repo: https://github.com/dbpedia/extraction-framework (GPL-2.0) — NO upstream code copied.
This is an independent OKTIMAS adapter that queries public DBpedia SPARQL endpoint.

Commands: dbpedia check|sparql <query>|resource <name>|lookup <term>|audit [n]
"""
from __future__ import annotations
import json, os, urllib.parse, urllib.request
from pathlib import Path

VERSION="1.0.0-oktimas-cleanroom"
SOURCE_REPO="https://github.com/dbpedia/extraction-framework"
SOURCE_LICENSE_NOTE="Upstream repo is GPL-2.0; no upstream code copied. This adapter is original OKTIMAS code."
LICENSE="MIT (this adapter)"
_DATA=Path(__file__).resolve().parent/"data"
_AUDIT=_DATA/"dbpedia_audit.jsonl"
_USAGE="dbpedia: check | sparql <query> | resource <name> | lookup <term> | audit [n]"
_ENDPOINT="https://dbpedia.org/sparql"
_UA="OKTIMAS-dbpedia/1.0 (local agent)"

def audit_path(): return Path(os.environ.get("OKTIMAS_DBPEDIA_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("dbpedia",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def _http_json(url, timeout=15):
    req=urllib.request.Request(url, headers={"User-Agent":_UA,"Accept":"application/sparql-results+json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", errors="replace"))

def run_sparql(query:str, limit:int=10):
    q=(query or "").strip()
    if not q: return {"ok":False,"error":"query required"}
    # safety: force limit if SELECT without LIMIT
    ql=q.lower()
    if ql.startswith("select") and " limit " not in ql:
        q = q.rstrip().rstrip(";") + f" LIMIT {max(1,min(int(limit or 10),50))}"
    url=_ENDPOINT+"?format=json&query="+urllib.parse.quote(q)
    data=_http_json(url)
    rows=data.get("results",{}).get("bindings",[])
    _audit("sparql",{"n":len(rows)})
    return {"ok":True,"count":len(rows),"rows":rows[:limit]}

def resource(name:str):
    name=(name or "").strip().replace(" ","_")
    if not name: return {"ok":False,"error":"resource name required"}
    q=f"SELECT ?p ?o WHERE {{ <http://dbpedia.org/resource/{name}> ?p ?o }} LIMIT 20"
    return run_sparql(q, limit=20)

def lookup(term:str):
    t=(term or "").strip()
    if not t: return {"ok":False,"error":"term required"}
    url="https://lookup.dbpedia.org/api/search?query="+urllib.parse.quote(t)+"&format=JSON&maxResults=5"
    try:
        req=urllib.request.Request(url, headers={"User-Agent":_UA,"Accept":"application/json"})
        with urllib.request.urlopen(req, timeout=15) as r:
            data=json.loads(r.read().decode("utf-8", errors="replace"))
        docs=(data.get("docs") or []) if isinstance(data, dict) else []
        items=[{"label":(d.get("label") or [""])[0] if isinstance(d.get("label"),list) else d.get("label"), "resource":(d.get("resource") or [""])[0] if isinstance(d.get("resource"),list) else d.get("resource")} for d in docs[:10]]
        _audit("lookup",{"n":len(items)})
        return {"ok":True,"count":len(items),"items":items}
    except Exception as e:
        return {"ok":False,"error":str(e)}

def check_view():
    return f"DBPEDIA SPARQL LAYER v{VERSION} — clean-room adapter ({LICENSE}) | endpoint={_ENDPOINT} | upstream={SOURCE_REPO} (GPL-2.0, NO code copied)"

def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "dbpedia audit khali hai."
    return "dbpedia audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)

def handle_dbpedia_command(text:str, raw:str=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("dbpedia","dbp"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    if sub=="sparql":
        r=run_sparql(rest)
        if not r.get("ok"): return f"❌ {r.get('error')}"
        lines=[f"DBPEDIA SPARQL rows={r['count']}"]
        for row in r["rows"][:10]:
            compact={k:v.get("value") for k,v in row.items() if isinstance(v,dict)}
            lines.append("  - "+json.dumps(compact, ensure_ascii=False)[:300])
        return "\n".join(lines)
    if sub=="resource":
        r=resource(rest); 
        if not r.get("ok"): return f"❌ {r.get('error')}"
        lines=[f"DBPEDIA RESOURCE {rest} rows={r['count']}"]
        for row in r["rows"][:10]:
            compact={k:v.get("value") for k,v in row.items() if isinstance(v,dict)}
            lines.append("  - "+json.dumps(compact, ensure_ascii=False)[:300])
        return "\n".join(lines)
    if sub=="lookup":
        r=lookup(rest); 
        if not r.get("ok"): return f"❌ {r.get('error')}"
        return "DBPEDIA LOOKUP:\n"+"\n".join(f"  - {i.get('label')} :: {i.get('resource')}" for i in r.get("items",[]))
    return f"❌ {_USAGE}"

def tool_dbpedia(op="check", query="", name="", limit=10):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="sparql": return json.dumps(run_sparql(query or name, int(limit or 10)), ensure_ascii=False)
        if op=="resource": return json.dumps(resource(name or query), ensure_ascii=False)
        if op=="lookup": return json.dumps(lookup(name or query), ensure_ascii=False)
        if op=="audit": return audit_view(int(limit or 20))
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ dbpedia error: {e}"

__all__=["VERSION","SOURCE_REPO","LICENSE","run_sparql","resource","lookup","check_view","handle_dbpedia_command","tool_dbpedia"]
