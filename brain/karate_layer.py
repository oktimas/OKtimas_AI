"""Karate adapter layer v1.0
Source repo: https://github.com/karatelabs/karate (MIT). No upstream code copied.
Commands: karate check|info|template <url>|plan|audit [n]
"""
from __future__ import annotations
import json, os, shutil
from pathlib import Path
VERSION="1.0.0-oktimas-adapter"; SOURCE="https://github.com/karatelabs/karate"; LICENSE="MIT"
_DATA=Path(__file__).resolve().parent/"data"; _AUDIT=_DATA/"karate_audit.jsonl"
_USAGE="karate: check | info | template <url> | plan | audit [n]"
def audit_path(): return Path(os.environ.get("OKTIMAS_KARATE_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("karate",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def info(): return {"ok":True,"name":"Karate","source":SOURCE,"license":LICENSE,"summary":"API/UI/perf testing framework (Gherkin + Java/JS engine).","install":"see https://github.com/karatelabs/karate#getting-started"}
def template(url="https://example.com"):
    url=(url or "https://example.com").strip()
    feature=f"""Feature: sample api test

Scenario: get page
  Given url '{url}'
  When method get
  Then status 200
"""
    _audit("template",{"url":url}); return {"ok":True,"url":url,"feature":feature}
def plan(): return {"ok":True,"steps":["add karate dependency or use standalone jar","write *.feature files","run: java -jar karate.jar test.feature"],"note":"Manual/explicit execution only."}
def check_view():
    java=shutil.which("java")
    return f"KARATE LAYER v{VERSION} — {SOURCE} ({LICENSE}) | java={'yes' if java else 'no'}"
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "karate audit khali hai."
    return "karate audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)
def handle_karate_command(text, raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="karate": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="template": return template(rest or "https://example.com")["feature"]
    if sub=="plan": return json.dumps(plan(), indent=2, ensure_ascii=False)
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    return f"❌ {_USAGE}"
def tool_karate(op="check", url="https://example.com"):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="template": return json.dumps(template(url), ensure_ascii=False)
        if op=="plan": return json.dumps(plan(), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ karate error: {e}"
