"""Robot Framework Browser adapter layer v1.0
Source repo: https://github.com/MarketSquare/robotframework-browser (Apache-2.0).
No upstream source code copied; OKTIMAS adapter/helper.
Playwright-based browser automation library for Robot Framework.

Commands: rfbrowser check|info|template <url>|keywords|audit [n]
"""
from __future__ import annotations
import json, os, shutil
from pathlib import Path

VERSION="1.0.0-oktimas-adapter"
SOURCE="https://github.com/MarketSquare/robotframework-browser"
LICENSE="Apache-2.0"
_DATA=Path(__file__).resolve().parent/"data"
_AUDIT=_DATA/"rfbrowser_audit.jsonl"
_USAGE="rfbrowser: check | info | template <url> | keywords | audit [n]"

def audit_path(): return Path(os.environ.get("OKTIMAS_RFBROWSER_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("rfbrowser",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass

def info():
    return {"ok":True,"name":"Robot Framework Browser","source":SOURCE,"license":LICENSE,
            "summary":"Playwright-powered browser automation library for Robot Framework.",
            "install":"pip install robotframework-browser && rfbrowser init"}

def template(url:str="https://example.com"):
    url=(url or "https://example.com").strip()
    robot=f"""*** Settings ***
Library    Browser

*** Test Cases ***
Open Example Page
    New Browser    chromium    headless=true
    New Page    {url}
    Get Title    ==    Example Domain
    Close Browser
"""
    _audit("template",{"url":url})
    return {"ok":True,"url":url,"robot":robot}

def keywords():
    return {"ok":True,"keywords":["New Browser","New Page","Click","Fill Text","Get Title","Get Text","Wait For Elements State","Take Screenshot","Close Browser"]}

def check_view():
    robot=shutil.which("robot"); rfb=shutil.which("rfbrowser")
    return f"RF BROWSER LAYER v{VERSION} — {SOURCE} ({LICENSE}) | robot={'yes' if robot else 'no'} rfbrowser={'yes' if rfb else 'no'}"

def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "rfbrowser audit khali hai."
    return "rfbrowser audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)

def handle_rfbrowser_command(text:str, raw:str=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("rfbrowser","robotbrowser"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="keywords": return "RF Browser keywords:\n"+"\n".join("  - "+k for k in keywords()["keywords"])
    if sub=="template": return template(rest or "https://example.com")["robot"]
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    return f"❌ {_USAGE}"

def tool_rfbrowser(op="check", url="https://example.com"):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="keywords": return json.dumps(keywords(), ensure_ascii=False)
        if op=="template": return json.dumps(template(url), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ rfbrowser error: {e}"
