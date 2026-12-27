"""goldsmith/Wikipedia adapter layer v1.0
Source repo: https://github.com/goldsmith/Wikipedia (MIT, Jonathan Goldsmith).
No upstream source code copied; this is an OKTIMAS adapter/wrapper.
Uses optional `wikipedia` pip package when installed, else stdlib MediaWiki API fallback.

Commands: gwiki check|search <q>|summary <title>|page <title>|geosearch <lat> <lon>|lang [code]|audit [n]
"""
from __future__ import annotations
import json, os, time, urllib.parse, urllib.request
from pathlib import Path
from typing import Any, Dict, List

VERSION="1.0.0-oktimas-adapter"
SOURCE="https://github.com/goldsmith/Wikipedia"
LICENSE="MIT"
_DATA=Path(__file__).resolve().parent/"data"
_AUDIT=_DATA/"wikipedia_goldsmith_audit.jsonl"
_USAGE=("gwiki: check | search <query> | summary <title> | page <title> | geosearch <lat> <lon> | lang [code] | audit [n]")
_UA="OKTIMAS-gwiki/1.0 (local agent; contact: local)"
_LANG={"value":"en"}

def audit_path(): return Path(os.environ.get("OKTIMAS_GWIKI_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("gwiki",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass

def _pkg():
    try:
        import wikipedia as w  # type: ignore
        return w
    except Exception:
        return None

def _http_json(url:str, timeout=10)->Dict[str,Any]:
    req=urllib.request.Request(url, headers={"User-Agent":_UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", errors="replace"))

def set_lang(code:str="en")->str:
    code=(code or "en").strip() or "en"; _LANG["value"]=code
    w=_pkg()
    if w:
        try: w.set_lang(code)
        except Exception: pass
    return code

def search(query:str, limit:int=8)->Dict[str,Any]:
    q=(query or "").strip()
    if not q: return {"ok":False,"error":"query required"}
    w=_pkg()
    if w:
        try:
            w.set_lang(_LANG["value"])
            res=w.search(q, results=limit)
            _audit("search",{"q":q,"n":len(res),"backend":"pkg"})
            return {"ok":True,"query":q,"results":list(res),"backend":"pkg"}
        except Exception:
            pass
    url=("https://"+_LANG["value"]+".wikipedia.org/w/api.php?action=opensearch&search="+urllib.parse.quote(q)+"&limit="+str(int(limit))+"&namespace=0&format=json")
    data=_http_json(url)
    res=data[1] if isinstance(data,list) and len(data)>1 else []
    _audit("search",{"q":q,"n":len(res),"backend":"api"})
    return {"ok":True,"query":q,"results":list(res),"backend":"api"}

def summary(title:str, sentences:int=3)->Dict[str,Any]:
    t=(title or "").strip()
    if not t: return {"ok":False,"error":"title required"}
    w=_pkg()
    if w:
        try:
            w.set_lang(_LANG["value"])
            s=w.summary(t, sentences=sentences, auto_suggest=False, redirect=True)
            page=w.page(t, auto_suggest=False, redirect=True)
            _audit("summary",{"title":t,"backend":"pkg"})
            return {"ok":True,"title":page.title,"summary":s,"url":page.url,"backend":"pkg"}
        except Exception:
            pass
    url=("https://"+_LANG["value"]+".wikipedia.org/api/rest_v1/page/summary/"+urllib.parse.quote(t.replace(" ","_")))
    data=_http_json(url)
    if data.get("type")=="https://mediawiki.org/wiki/HyperSwitch/errors/not_found":
        return {"ok":False,"error":f"not found: {t}"}
    _audit("summary",{"title":t,"backend":"api"})
    return {"ok":True,"title":data.get("title",t),"summary":data.get("extract",""),"url":(data.get("content_urls",{}).get("desktop",{}).get("page","")),"backend":"api"}

def page_info(title:str)->Dict[str,Any]:
    t=(title or "").strip()
    if not t: return {"ok":False,"error":"title required"}
    w=_pkg()
    if w:
        try:
            w.set_lang(_LANG["value"])
            p=w.page(t, auto_suggest=False, redirect=True)
            _audit("page",{"title":t,"backend":"pkg"})
            return {"ok":True,"title":p.title,"url":p.url,"summary":(p.summary[:800] if p.summary else ""),"links":list(p.links)[:20],"categories":list(p.categories)[:20],"backend":"pkg"}
        except Exception:
            pass
    s=summary(t, sentences=5)
    if not s.get("ok"): return s
    s["links"]=[]; s["categories"]=[]; s["backend"]="api"
    _audit("page",{"title":t,"backend":"api"})
    return s

def geosearch(lat:float, lon:float, limit:int=5)->Dict[str,Any]:
    w=_pkg()
    if w:
        try:
            w.set_lang(_LANG["value"])
            res=w.geosearch(lat, lon, results=limit)
            _audit("geosearch",{"lat":lat,"lon":lon,"n":len(res),"backend":"pkg"})
            return {"ok":True,"lat":lat,"lon":lon,"results":list(res),"backend":"pkg"}
        except Exception:
            pass
    url=("https://"+_LANG["value"]+".wikipedia.org/w/api.php?action=query&list=geosearch&gscoord="+str(lat)+"%7C"+str(lon)+"&gsradius=10000&gslimit="+str(int(limit))+"&format=json")
    data=_http_json(url)
    res=[x.get("title") for x in (((data.get("query") or {}).get("geosearch")) or []) if x.get("title")]
    _audit("geosearch",{"lat":lat,"lon":lon,"n":len(res),"backend":"api"})
    return {"ok":True,"lat":lat,"lon":lon,"results":res,"backend":"api"}

def check_view():
    w=_pkg(); backend="pkg:wikipedia" if w else "stdlib-mediawiki-api-fallback"
    return f"GOLDSMITH WIKIPEDIA LAYER v{VERSION} — {SOURCE} ({LICENSE}) | lang={_LANG['value']} backend={backend}"

def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "gwiki audit khali hai."
    return "gwiki audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)

def handle_gwiki_command(text:str, raw:str=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("gwiki","goldwiki"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    if sub=="lang":
        code=rest.strip() or _LANG["value"]; set_lang(code); return f"gwiki lang={_LANG['value']}"
    if sub=="search":
        if not rest.strip(): return "❌ gwiki search <query>"
        r=search(rest.strip()); 
        return f"❌ {r.get('error')}" if not r.get("ok") else "GWIKI SEARCH ("+r["backend"]+"):\n"+"\n".join(f"  - {x}" for x in r["results"])
    if sub=="summary":
        if not rest.strip(): return "❌ gwiki summary <title>"
        r=summary(rest.strip()); 
        return f"❌ {r.get('error')}" if not r.get("ok") else f"GWIKI SUMMARY ({r['backend']}) {r['title']}\n{r.get('summary','')}\n{r.get('url','')}"
    if sub=="page":
        if not rest.strip(): return "❌ gwiki page <title>"
        r=page_info(rest.strip())
        if not r.get("ok"): return f"❌ {r.get('error')}"
        return f"GWIKI PAGE ({r['backend']}) {r['title']}\nURL: {r.get('url','')}\n{r.get('summary','')}\nLinks: {', '.join(r.get('links',[])[:8])}\nCategories: {', '.join(r.get('categories',[])[:8])}"
    if sub=="geosearch":
        bits=rest.split()
        if len(bits)<2: return "❌ gwiki geosearch <lat> <lon>"
        r=geosearch(float(bits[0]), float(bits[1])); 
        return f"❌ {r.get('error')}" if not r.get("ok") else "GWIKI GEOSEARCH ("+r["backend"]+"):\n"+"\n".join(f"  - {x}" for x in r["results"])
    return f"❌ {_USAGE}"

def tool_gwiki(op="check", query="", title="", lat=0.0, lon=0.0, lang="en", limit=8):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="lang": return f"gwiki lang={set_lang(lang or 'en')}"
        if op=="search": return json.dumps(search(query or title, int(limit or 8)), ensure_ascii=False)
        if op=="summary": return json.dumps(summary(title or query), ensure_ascii=False)
        if op=="page": return json.dumps(page_info(title or query), ensure_ascii=False)
        if op=="geosearch": return json.dumps(geosearch(float(lat), float(lon), int(limit or 5)), ensure_ascii=False)
        if op=="audit": return audit_view(int(limit or 20))
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ gwiki error: {e}"

__all__=["VERSION","SOURCE","LICENSE","search","summary","page_info","geosearch","set_lang","check_view","handle_gwiki_command","tool_gwiki"]
