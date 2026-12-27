"""Selenium web automation adapter layer v1.0
Source repo: https://github.com/SeleniumHQ/selenium (Apache-2.0).
Extends existing brain.selenium_integration bridge (no duplicate).
No upstream source code copied; OKTIMAS adapter/helper.

Commands: selenium check|info|template <url>|plan <url>|audit [n]
"""
from __future__ import annotations
import json, os, shutil
from pathlib import Path

VERSION="1.0.0-oktimas-adapter"
SOURCE="https://github.com/SeleniumHQ/selenium"
LICENSE="Apache-2.0"
_DATA=Path(__file__).resolve().parent/"data"
_AUDIT=_DATA/"selenium_web_audit.jsonl"
_USAGE="selenium: check | info | template <url> | plan <url> | audit [n]"

def audit_path(): return Path(os.environ.get("OKTIMAS_SELENIUM_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("selenium",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass

def _bridge():
    try:
        from brain import selenium_integration as si
        return si
    except Exception:
        return None

def info():
    si=_bridge()
    base=si.selenium_get_info() if si and hasattr(si,"selenium_get_info") else {"name":"Selenium","repo":SOURCE,"license":LICENSE}
    base.update({"layer_version":VERSION,"summary":"Browser automation via WebDriver (Python binding)."})
    return base

def template(url:str="https://example.com"):
    url=(url or "https://example.com").strip()
    code=f'''from selenium import webdriver
from selenium.webdriver.common.by import By

driver = webdriver.Chrome()
try:
    driver.get({url!r})
    print(driver.title)
finally:
    driver.quit()
'''
    _audit("template",{"url":url})
    return {"ok":True,"url":url,"python":code}

def plan(url:str="https://example.com"):
    url=(url or "https://example.com").strip()
    return {"ok":True,"url":url,"steps":["check webdriver/browser installed","create driver","open url","extract title/screenshot","quit driver"],"note":"Execution is manual/explicit; no auto-browser launch by this adapter."}

def check_view():
    si=_bridge()
    avail=si.is_selenium_available() if si and hasattr(si,"is_selenium_available") else False
    chrome=shutil.which("chromedriver") or shutil.which("msedgedriver") or shutil.which("geckodriver")
    return f"SELENIUM LAYER v{VERSION} — {SOURCE} ({LICENSE}) | python_pkg={'yes' if avail else 'no'} webdriver={'yes' if chrome else 'no'}"

def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "selenium audit khali hai."
    return "selenium audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)

def handle_selenium_command(text:str, raw:str=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="selenium": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="template": return template(rest or "https://example.com")["python"]
    if sub=="plan": return json.dumps(plan(rest or "https://example.com"), indent=2, ensure_ascii=False)
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    return f"❌ {_USAGE}"

def tool_selenium(op="check", url="https://example.com"):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="template": return json.dumps(template(url), ensure_ascii=False)
        if op=="plan": return json.dumps(plan(url), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ selenium error: {e}"
