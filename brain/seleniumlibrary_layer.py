"""SeleniumLibrary adapter layer v1.0
Source repo: https://github.com/robotframework/SeleniumLibrary (Apache-2.0).
No upstream source code copied; OKTIMAS adapter/helper.
Robot Framework library for web testing with Selenium.

Commands: sellib check|info|template <url>|keywords|audit [n]
"""
from __future__ import annotations
import json, os, shutil
from pathlib import Path

VERSION="1.0.0-oktimas-adapter"
SOURCE="https://github.com/robotframework/SeleniumLibrary"
LICENSE="Apache-2.0"
_DATA=Path(__file__).resolve().parent/"data"
_AUDIT=_DATA/"seleniumlibrary_audit.jsonl"
_USAGE="sellib: check | info | template <url> | keywords | audit [n]"

def audit_path(): return Path(os.environ.get("OKTIMAS_SELLIB_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("sellib",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass

def info():
    return {"ok":True,"name":"SeleniumLibrary","source":SOURCE,"license":LICENSE,
            "summary":"Robot Framework web testing library powered by Selenium/WebDriver.",
            "install":"pip install robotframework-seleniumlibrary"}

def template(url:str="https://example.com"):
    url=(url or "https://example.com").strip()
    robot=f"""*** Settings ***
Library    SeleniumLibrary

*** Test Cases ***
Open Example Page
    Open Browser    {url}    chrome
    Title Should Be    Example Domain
    [Teardown]    Close Browser
"""
    _audit("template",{"url":url})
    return {"ok":True,"url":url,"robot":robot}

def keywords():
    return {"ok":True,"keywords":["Open Browser","Close Browser","Click Element","Input Text","Wait Until Element Is Visible","Title Should Be","Page Should Contain","Capture Page Screenshot"]}

def check_view():
    py=shutil.which("python"); robot=shutil.which("robot")
    return f"SELENIUMLIBRARY LAYER v{VERSION} — {SOURCE} ({LICENSE}) | python={'yes' if py else 'no'} robot={'yes' if robot else 'no'}"

def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "sellib audit khali hai."
    return "sellib audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)

def handle_sellib_command(text:str, raw:str=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("sellib","seleniumlibrary"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="keywords": return "SeleniumLibrary keywords:\n"+"\n".join("  - "+k for k in keywords()["keywords"])
    if sub=="template": return template(rest or "https://example.com")["robot"]
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    return f"❌ {_USAGE}"

def tool_sellib(op="check", url="https://example.com"):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="keywords": return json.dumps(keywords(), ensure_ascii=False)
        if op=="template": return json.dumps(template(url), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ sellib error: {e}"
