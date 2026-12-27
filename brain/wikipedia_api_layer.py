"""Wikipedia-API adapter layer v1.0
Source repo: https://github.com/martin-majlis/Wikipedia-API (MIT).
No upstream source code copied; OKTIMAS adapter/wrapper.
Uses optional `wikipediaapi` package when installed, else stdlib MediaWiki API fallback.

Commands: wapi check|page <title>|sections <title>|links <title>|langlinks <title>|category <cat>|lang [code]|audit [n]
"""
from __future__ import annotations
import json, os, urllib.parse, urllib.request
from pathlib import Path
from typing import Any, Dict, List

VERSION="1.0.0-oktimas-adapter"
SOURCE="https://github.com/martin-majlis/Wikipedia-API"
LICENSE="MIT"
_DATA=Path(__file__).resolve().parent/"data"
_AUDIT=_DATA/"wikipedia_api_audit.jsonl"
_USAGE=("wapi: check | page <title> | sections <title> | links <title> | langlinks <title> | category <cat> | lang [code] | audit [n]")
_UA="OKTIMAS-wapi/1.0 (local agent)"
_LANG={"value":"en"}

def audit_path(): return Path(os.environ.get("OKTIMAS_WAPI_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("wapi",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass

def _pkg():
    try:
        import wikipediaapi  # type: ignore
        return wikipediaapi
    except Exception:
        return None

def _http_json(url:str, timeout=10)->Dict[str,Any]:
    req=urllib.request.Request(url, headers={"User-Agent":_UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", errors="replace"))

def set_lang(code:str="en")->str:
    code=(code or "en").strip() or "en"; _LANG["value"]=code; return code

def page(title:str)->Dict[str,Any]:
    t=(title or "").strip()
    if not t: return {"ok":False,"error":"title required"}
    w=_pkg()
    if w:
        try:
            api=w.Wikipedia(user_agent=_UA, language=_LANG["value"])
            p=api.page(t)
            if not p.exists(): return {"ok":False,"error":f"not found: {t}"}
            _audit("page",{"title":t,"backend":"pkg"})
            return {"ok":True,"title":p.title,"summary":p.summary[:1000],"url":p.fullurl,"exists":True,"backend":"pkg"}
        except Exception:
            pass
    url=("https://"+_LANG["value"]+".wikipedia.org/w/api.php?action=query&prop=extracts|info&exintro=1&explaintext=1&inprop=url&redirects=1&titles="+urllib.parse.quote(t)+"&format=json")
    data=_http_json(url)
    pages=((data.get("query") or {}).get("pages") or {})
    p=next(iter(pages.values()),{})
    if not p or str(p.get("pageid","-1"))=="-1": return {"ok":False,"error":f"not found: {t}"}
    _audit("page",{"title":t,"backend":"api"})
    return {"ok":True,"title":p.get("title",t),"summary":(p.get("extract","") or "")[:1000],"url":p.get("fullurl",""),"exists":True,"backend":"api"}

def sections(title:str)->Dict[str,Any]:
    t=(title or "").strip()
    if not t: return {"ok":False,"error":"title required"}
    w=_pkg()
    if w:
        try:
            api=w.Wikipedia(user_agent=_UA, language=_LANG["value"])
            p=api.page(t)
            if not p.exists(): return {"ok":False,"error":f"not found: {t}"}
            secs=[s.title for s in p.sections]
            _audit("sections",{"title":t,"n":len(secs),"backend":"pkg"})
            return {"ok":True,"title":p.title,"sections":secs,"backend":"pkg"}
        except Exception:
            pass
    url=("https://"+_LANG["value"]+".wikipedia.org/w/api.php?action=parse&page="+urllib.parse.quote(t)+"&prop=sections&redirects=1&format=json")
    data=_http_json(url)
    secs=[s.get("line","") for s in ((data.get("parse") or {}).get("sections") or []) if s.get("line")]
    _audit("sections",{"title":t,"n":len(secs),"backend":"api"})
    return {"ok":True,"title":t,"sections":secs,"backend":"api"}

def links(title:str, limit:int=20)->Dict[str,Any]:
    t=(title or "").strip()
    if not t: return {"ok":False,"error":"title required"}
    w=_pkg()
    if w:
        try:
            api=w.Wikipedia(user_agent=_UA, language=_LANG["value"])
            p=api.page(t)
            if not p.exists(): return {"ok":False,"error":f"not found: {t}"}
            res=list(p.links.keys())[:limit]
            _audit("links",{"title":t,"n":len(res),"backend":"pkg"})
            return {"ok":True,"title":p.title,"links":res,"backend":"pkg"}
        except Exception:
            pass
    url=("https://"+_LANG["value"]+".wikipedia.org/w/api.php?action=query&prop=links&pllimit="+str(int(limit))+"&titles="+urllib.parse.quote(t)+"&redirects=1&format=json")
    data=_http_json(url)
    pages=((data.get("query") or {}).get("pages") or {})
    p=next(iter(pages.values()),{})
    res=[x.get("title") for x in (p.get("links") or []) if x.get("title")]
    _audit("links",{"title":t,"n":len(res),"backend":"api"})
    return {"ok":True,"title":p.get("title",t),"links":res,"backend":"api"}

def langlinks(title:str, limit:int=20)->Dict[str,Any]:
    t=(title or "").strip()
    if not t: return {"ok":False,"error":"title required"}
    w=_pkg()
    if w:
        try:
            api=w.Wikipedia(user_agent=_UA, language=_LANG["value"])
            p=api.page(t)
            if not p.exists(): return {"ok":False,"error":f"not found: {t}"}
            res=[{"lang":k,"title":v.title} for k,v in list(p.langlinks.items())[:limit]]
            _audit("langlinks",{"title":t,"n":len(res),"backend":"pkg"})
            return {"ok":True,"title":p.title,"langlinks":res,"backend":"pkg"}
        except Exception:
            pass
    url=("https://"+_LANG["value"]+".wikipedia.org/w/api.php?action=query&prop=langlinks&lllimit="+str(int(limit))+"&titles="+urllib.parse.quote(t)+"&redirects=1&format=json")
    data=_http_json(url)
    pages=((data.get("query") or {}).get("pages") or {})
    p=next(iter(pages.values()),{})
    res=[{"lang":x.get("lang"),"title":x.get("*")} for x in (p.get("langlinks") or [])]
    _audit("langlinks",{"title":t,"n":len(res),"backend":"api"})
    return {"ok":True,"title":p.get("title",t),"langlinks":res,"backend":"api"}

def category_members(category:str, limit:int=20)->Dict[str,Any]:
    c=(category or "").strip()
    if not c: return {"ok":False,"error":"category required"}
    if not c.lower().startswith("category:"): c="Category:"+c
    w=_pkg()
    if w:
        try:
            api=w.Wikipedia(user_agent=_UA, language=_LANG["value"])
            cat=api.page(c)
            if not cat.exists(): return {"ok":False,"error":f"not found: {c}"}
            res=list(cat.categorymembers.keys())[:limit]
            _audit("category",{"cat":c,"n":len(res),"backend":"pkg"})
            return {"ok":True,"category":c,"members":res,"backend":"pkg"}
        except Exception:
            pass
    url=("https://"+_LANG["value"]+".wikipedia.org/w/api.php?action=query&list=categorymembers&cmtitle="+urllib.parse.quote(c)+"&cmlimit="+str(int(limit))+"&format=json")
    data=_http_json(url)
    res=[x.get("title") for x in (((data.get("query") or {}).get("categorymembers")) or []) if x.get("title")]
    _audit("category",{"cat":c,"n":len(res),"backend":"api"})
    return {"ok":True,"category":c,"members":res,"backend":"api"}

def check_view():
    w=_pkg(); backend="pkg:wikipediaapi" if w else "stdlib-mediawiki-api-fallback"
    return f"WIKIPEDIA-API LAYER v{VERSION} — {SOURCE} ({LICENSE}) | lang={_LANG['value']} backend={backend}"

def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "wapi audit khali hai."
    return "wapi audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)

def handle_wapi_command(text:str, raw:str=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("wapi","wikiapi"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    if sub=="lang":
        code=rest.strip() or _LANG["value"]; set_lang(code); return f"wapi lang={_LANG['value']}"
    if sub=="page":
        if not rest.strip(): return "❌ wapi page <title>"
        r=page(rest.strip()); return f"❌ {r.get('error')}" if not r.get("ok") else f"WAPI PAGE ({r['backend']}) {r['title']}\n{r.get('summary','')}\n{r.get('url','')}"
    if sub=="sections":
        r=sections(rest.strip()); return f"❌ {r.get('error')}" if not r.get("ok") else "WAPI SECTIONS ("+r['backend']+"):\n"+"\n".join(f"  - {s}" for s in r['sections'][:30])
    if sub=="links":
        r=links(rest.strip()); return f"❌ {r.get('error')}" if not r.get("ok") else "WAPI LINKS ("+r['backend']+"):\n"+"\n".join(f"  - {x}" for x in r['links'][:30])
    if sub=="langlinks":
        r=langlinks(rest.strip()); return f"❌ {r.get('error')}" if not r.get("ok") else "WAPI LANGLINKS ("+r['backend']+"):\n"+"\n".join(f"  - {x['lang']}: {x['title']}" for x in r['langlinks'][:30])
    if sub=="category":
        r=category_members(rest.strip()); return f"❌ {r.get('error')}" if not r.get("ok") else "WAPI CATEGORY ("+r['backend']+"):\n"+"\n".join(f"  - {x}" for x in r['members'][:30])
    return f"❌ {_USAGE}"

def tool_wapi(op="check", title="", category="", lang="en", limit=20):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="lang": return f"wapi lang={set_lang(lang or 'en')}"
        if op=="page": return json.dumps(page(title), ensure_ascii=False)
        if op=="sections": return json.dumps(sections(title), ensure_ascii=False)
        if op=="links": return json.dumps(links(title, int(limit or 20)), ensure_ascii=False)
        if op=="langlinks": return json.dumps(langlinks(title, int(limit or 20)), ensure_ascii=False)
        if op=="category": return json.dumps(category_members(category or title, int(limit or 20)), ensure_ascii=False)
        if op=="audit": return audit_view(int(limit or 20))
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ wapi error: {e}"

__all__=["VERSION","SOURCE","LICENSE","page","sections","links","langlinks","category_members","set_lang","check_view","handle_wapi_command","tool_wapi"]
