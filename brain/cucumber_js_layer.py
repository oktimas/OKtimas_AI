"""Cucumber JS adapter layer v1.0
Source repo: https://github.com/cucumber/cucumber-js (MIT). No upstream code copied.
Commands: cucumberjs check|info|template <name>|plan|audit [n]
"""
from __future__ import annotations
import json, os, shutil
from pathlib import Path
VERSION="1.0.0-oktimas-adapter"; SOURCE="https://github.com/cucumber/cucumber-js"; LICENSE="MIT"
_DATA=Path(__file__).resolve().parent/"data"; _AUDIT=_DATA/"cucumber_js_audit.jsonl"
_USAGE="cucumberjs: check | info | template <name> | plan | audit [n]"
def audit_path(): return Path(os.environ.get("OKTIMAS_CUCUMBERJS_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("cucumberjs",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def info(): return {"ok":True,"name":"Cucumber JS","source":SOURCE,"license":LICENSE,"summary":"BDD testing for JavaScript/Node.js (Gherkin).","install":"npm install --save-dev @cucumber/cucumber"}
def template(name="Example"):
    name=(name or "Example").strip()
    feature=f"""Feature: {name}
  Scenario: basic check
    Given I have a working setup
    When I run the scenario
    Then I should see success
"""
    _audit("template",{"name":name}); return {"ok":True,"name":name,"feature":feature}
def plan(): return {"ok":True,"steps":["npm i -D @cucumber/cucumber","write features/*.feature","write step definitions","run: npx cucumber-js"],"note":"Manual/explicit execution only."}
def check_view():
    npx=shutil.which("npx") or shutil.which("npx.cmd")
    return f"CUCUMBER-JS LAYER v{VERSION} — {SOURCE} ({LICENSE}) | npx={'yes' if npx else 'no'}"
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "cucumberjs audit khali hai."
    return "cucumberjs audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)
def handle_cucumberjs_command(text, raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("cucumberjs","cucumber-js"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="template": return template(rest or "Example")["feature"]
    if sub=="plan": return json.dumps(plan(), indent=2, ensure_ascii=False)
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    return f"❌ {_USAGE}"
def tool_cucumberjs(op="check", name="Example"):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="template": return json.dumps(template(name), ensure_ascii=False)
        if op=="plan": return json.dumps(plan(), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ cucumberjs error: {e}"
