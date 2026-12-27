"""mwparserfromhell adapter layer v1.0
Source repo: https://github.com/earwig/mwparserfromhell (MIT, Ben Kurtovic).
No upstream source code copied; OKTIMAS adapter/wrapper.
Uses optional `mwparserfromhell` package when installed, else limited stdlib fallback.

Commands: mwp check|parse <wikitext>|templates <wikitext>|links <wikitext>|headings <wikitext>|strip <wikitext>|audit [n]
"""
from __future__ import annotations
import json, os, re
from pathlib import Path
from typing import Any, Dict, List

VERSION="1.0.0-oktimas-adapter"
SOURCE="https://github.com/earwig/mwparserfromhell"
LICENSE="MIT"
_DATA=Path(__file__).resolve().parent/"data"
_AUDIT=_DATA/"mwparserfromhell_audit.jsonl"
_USAGE="mwp: check | parse <wikitext> | templates <wikitext> | links <wikitext> | headings <wikitext> | strip <wikitext> | audit [n]"

def audit_path(): return Path(os.environ.get("OKTIMAS_MWP_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("mwp",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def _pkg():
    try:
        import mwparserfromhell as mwp  # type: ignore
        return mwp
    except Exception:
        return None

def parse_text(text:str)->Dict[str,Any]:
    t=str(text or "")
    if not t.strip(): return {"ok":False,"error":"wikitext required"}
    mwp=_pkg()
    if mwp:
        code=mwp.parse(t)
        templates=[str(x.name).strip() for x in code.filter_templates()][:50]
        links=[str(x.title).strip() for x in code.filter_wikilinks()][:50]
        headings=[str(x.title).strip() for x in code.filter_headings()][:50]
        _audit("parse",{"backend":"pkg","templates":len(templates),"links":len(links)})
        return {"ok":True,"backend":"pkg","templates":templates,"links":links,"headings":headings,"text":code.strip_code().strip()[:2000]}
    # fallback (limited)
    templates=re.findall(r"\{\{\s*([^{}|#]+)", t)
    links=re.findall(r"\[\[([^\]|#]+)", t)
    headings=re.findall(r"^={2,}\s*([^=]+?)\s*={2,}", t, flags=re.MULTILINE)
    stripped=re.sub(r"\{\{[^{}]*\}\}"," ",t)
    stripped=re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", stripped)
    stripped=re.sub(r"\[\[([^\]]+)\]\]", r"\1", stripped)
    stripped=re.sub(r"'{2,}", "", stripped)
    stripped=re.sub(r"<[^>]+>", " ", stripped)
    stripped=re.sub(r"\s+"," ", stripped).strip()
    _audit("parse",{"backend":"fallback","templates":len(templates),"links":len(links)})
    return {"ok":True,"backend":"fallback-limited","templates":[x.strip() for x in templates][:50],"links":[x.strip() for x in links][:50],"headings":[x.strip() for x in headings][:50],"text":stripped[:2000]}

def check_view():
    mwp=_pkg(); backend="pkg:mwparserfromhell" if mwp else "stdlib-fallback-limited"
    return f"MWPARSERFROMHELL LAYER v{VERSION} — {SOURCE} ({LICENSE}) | backend={backend}"

def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "mwp audit khali hai."
    return "mwp audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)

def handle_mwp_command(text:str, raw:str=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("mwp","mwparser","mwparserfromhell"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    if sub in ("parse","templates","links","headings","strip"):
        r=parse_text(rest)
        if not r.get("ok"): return f"❌ {r.get('error')}"
        if sub=="templates": return "MWP TEMPLATES ("+r["backend"]+"):\n"+"\n".join(f"  - {x}" for x in r["templates"]) or "MWP templates: none"
        if sub=="links": return "MWP LINKS ("+r["backend"]+"):\n"+"\n".join(f"  - {x}" for x in r["links"]) or "MWP links: none"
        if sub=="headings": return "MWP HEADINGS ("+r["backend"]+"):\n"+"\n".join(f"  - {x}" for x in r["headings"]) or "MWP headings: none"
        if sub=="strip": return f"MWP STRIP ({r['backend']}):\n{r['text']}"
        return f"MWP PARSE ({r['backend']}) templates={len(r['templates'])} links={len(r['links'])} headings={len(r['headings'])}\n{r['text'][:800]}"
    return f"❌ {_USAGE}"

def tool_mwp(op="check", text=""):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="audit": return audit_view(20)
        r=parse_text(text)
        if not r.get("ok"): return json.dumps(r, ensure_ascii=False)
        if op in ("parse","templates","links","headings","strip"): return json.dumps(r, ensure_ascii=False)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ mwp error: {e}"

__all__=["VERSION","SOURCE","LICENSE","parse_text","check_view","handle_mwp_command","tool_mwp"]
