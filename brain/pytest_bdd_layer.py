"""pytest-bdd adapter layer v1.0
Source repo: https://github.com/pytest-dev/pytest-bdd (MIT). No upstream code copied.
Commands: pytestbdd check|info|template <name>|plan|audit [n]
"""
from __future__ import annotations
import json, os, shutil
from pathlib import Path
VERSION="1.0.0-oktimas-adapter"; SOURCE="https://github.com/pytest-dev/pytest-bdd"; LICENSE="MIT"
_DATA=Path(__file__).resolve().parent/"data"; _AUDIT=_DATA/"pytest_bdd_audit.jsonl"
_USAGE="pytestbdd: check | info | template <name> | plan | audit [n]"
def audit_path(): return Path(os.environ.get("OKTIMAS_PYTESTBDD_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("pytestbdd",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def info(): return {"ok":True,"name":"pytest-bdd","source":SOURCE,"license":LICENSE,"summary":"BDD for pytest (Gherkin feature files).","install":"pip install pytest-bdd"}
def template(name="example"):
    name=(name or "example").strip()
    feature=f"""Feature: {name}
  Scenario: simple scenario
    Given a precondition
    When an action happens
    Then result is ok
"""
    test="""from pytest_bdd import scenarios, given, when, then
scenarios('example.feature')
@given('a precondition')
def pre(): pass
@when('an action happens')
def act(): pass
@then('result is ok')
def res(): assert True
"""
    _audit("template",{"name":name}); return {"ok":True,"name":name,"feature":feature,"test":test}
def plan(): return {"ok":True,"steps":["pip install pytest-bdd","write features/*.feature","write tests/test_*.py with step defs","run: pytest"],"note":"Manual/explicit execution only."}
def check_view(): return f"PYTEST-BDD LAYER v{VERSION} — {SOURCE} ({LICENSE}) | pytest={'yes' if shutil.which('pytest') else 'no'}"
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "pytestbdd audit khali hai."
    return "pytestbdd audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)
def handle_pytestbdd_command(text, raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("pytestbdd","pytest-bdd"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="template": r=template(rest or "example"); return r["feature"]+"\n# test_steps.py\n"+r["test"]
    if sub=="plan": return json.dumps(plan(), indent=2, ensure_ascii=False)
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    return f"❌ {_USAGE}"
def tool_pytestbdd(op="check", name="example"):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="template": return json.dumps(template(name), ensure_ascii=False)
        if op=="plan": return json.dumps(plan(), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ pytestbdd error: {e}"
