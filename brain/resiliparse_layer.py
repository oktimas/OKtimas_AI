"""Resiliparse adapter layer v1.0
Source repo: https://github.com/chatnoir-eu/chatnoir-resiliparse (Apache-2.0).
No upstream source code copied; OKTIMAS adapter/wrapper.
Uses optional `resiliparse` package when installed; fallback to stdlib html/text extraction.

Commands: resil check|html2text <html>|links <html>|lang <text>|audit [n]
"""
from __future__ import annotations
import json, os, re
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Dict, List

VERSION="1.0.0-oktimas-adapter"
SOURCE="https://github.com/chatnoir-eu/chatnoir-resiliparse"
LICENSE="Apache-2.0"
_DATA=Path(__file__).resolve().parent/"data"
_AUDIT=_DATA/"resiliparse_audit.jsonl"
_USAGE="resil: check | html2text <html> | links <html> | lang <text> | audit [n]"

def audit_path(): return Path(os.environ.get("OKTIMAS_RESIL_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("resil",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass

def _pkg():
    try:
        import resiliparse  # type: ignore
        return resiliparse
    except Exception:
        return None

class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(); self.parts=[]; self._skip=False
    def handle_starttag(self, tag, attrs):
        if tag.lower() in ("script","style","noscript"): self._skip=True
    def handle_endtag(self, tag):
        if tag.lower() in ("script","style","noscript"): self._skip=False
        if tag.lower() in ("p","div","br","li","tr","h1","h2","h3","h4","h5","h6"): self.parts.append("\n")
    def handle_data(self, data):
        if not self._skip and data: self.parts.append(data)

def html2text(html:str)->Dict[str,Any]:
    h=str(html or "")
    if not h.strip(): return {"ok":False,"error":"html required"}
    # try resiliparse
    try:
        from resiliparse.extract.html2text import extract_plain_text  # type: ignore
        txt=extract_plain_text(h)
        _audit("html2text",{"backend":"pkg","n":len(txt)})
        return {"ok":True,"backend":"pkg:resiliparse","text":str(txt)[:10000]}
    except Exception:
        pass
    p=_TextExtractor(); p.feed(h); txt=re.sub(r"\n{3,}", "\n\n", "".join(p.parts))
    txt=re.sub(r"[ \t]+"," ", txt).strip()
    _audit("html2text",{"backend":"fallback","n":len(txt)})
    return {"ok":True,"backend":"stdlib-fallback","text":txt[:10000]}

def extract_links(html:str, limit:int=50)->Dict[str,Any]:
    h=str(html or "")
    if not h.strip(): return {"ok":False,"error":"html required"}
    try:
        from resiliparse.parse.html import HTMLTree  # type: ignore
        tree=HTMLTree.parse(h)
        links=[]
        for a in tree.body.get_elements_by_tag_name("a") if tree.body else []:
            href=a.getattr("href")
            if href: links.append(str(href))
            if len(links)>=limit: break
        _audit("links",{"backend":"pkg","n":len(links)})
        return {"ok":True,"backend":"pkg:resiliparse","links":links[:limit]}
    except Exception:
        pass
    links=re.findall(r'href=["\']([^"\']+)["\']', h, flags=re.I)
    out=[]; seen=set()
    for x in links:
        if x in seen: continue
        seen.add(x); out.append(x)
        if len(out)>=limit: break
    _audit("links",{"backend":"fallback","n":len(out)})
    return {"ok":True,"backend":"stdlib-fallback","links":out}

def detect_lang(text:str)->Dict[str,Any]:
    t=str(text or "").strip()
    if not t: return {"ok":False,"error":"text required"}
    try:
        from resiliparse.extract.lang import detect_fast  # type: ignore
        lang=detect_fast(t)
        _audit("lang",{"backend":"pkg"})
        return {"ok":True,"backend":"pkg:resiliparse","lang":str(lang)}
    except Exception:
        pass
    # tiny heuristic fallback
    latin=sum(ch.isascii() and ch.isalpha() for ch in t)
    arabic=sum('\u0600' <= ch <= '\u06FF' for ch in t)
    lang="ur/ar-script" if arabic>latin else "en/latin-unknown"
    _audit("lang",{"backend":"fallback"})
    return {"ok":True,"backend":"heuristic-fallback","lang":lang}

def check_view():
    pkg=_pkg(); backend="pkg:resiliparse" if pkg else "stdlib-fallback"
    return f"RESILIPARSE LAYER v{VERSION} — {SOURCE} ({LICENSE}) | backend={backend}"

def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "resil audit khali hai."
    return "resil audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)

def handle_resil_command(text:str, raw:str=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("resil","resiliparse"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    if sub=="html2text":
        r=html2text(rest); return f"❌ {r.get('error')}" if not r.get("ok") else f"RESIL HTML2TEXT ({r['backend']}):\n{r['text'][:1500]}"
    if sub=="links":
        r=extract_links(rest); return f"❌ {r.get('error')}" if not r.get("ok") else "RESIL LINKS ("+r['backend']+"):\n"+"\n".join(f"  - {x}" for x in r['links'][:30])
    if sub=="lang":
        r=detect_lang(rest); return f"❌ {r.get('error')}" if not r.get("ok") else f"RESIL LANG ({r['backend']}): {r['lang']}"
    return f"❌ {_USAGE}"

def tool_resil(op="check", text="", html="", limit=50):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="html2text": return json.dumps(html2text(html or text), ensure_ascii=False)
        if op=="links": return json.dumps(extract_links(html or text, int(limit or 50)), ensure_ascii=False)
        if op=="lang": return json.dumps(detect_lang(text or html), ensure_ascii=False)
        if op=="audit": return audit_view(int(limit or 20))
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ resil error: {e}"

__all__=["VERSION","SOURCE","LICENSE","html2text","extract_links","detect_lang","check_view","handle_resil_command","tool_resil"]
