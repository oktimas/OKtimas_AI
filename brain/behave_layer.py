"""Behave adapter layer v1.0
Source repo: https://github.com/behave/behave (BSD/MIT-style permissive; license text includes BSD terms). No upstream code copied.
Commands: behave check|info|template <name>|plan|audit [n]
"""
from __future__ import annotations
import json, os, shutil
from pathlib import Path
VERSION="1.0.0-oktimas-adapter"; SOURCE="https://github.com/behave/behave"; LICENSE="BSD-3-Clause (permissive)"
_DATA=Path(__file__).resolve().parent/"data"; _AUDIT=_DATA/"behave_audit.jsonl"
_USAGE="behave: check | info | template <name> | plan | audit [n]"
def audit_path(): return Path(os.environ.get("OKTIMAS_BEHAVE_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("behave",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def info(): return {"ok":True,"name":"Behave","source":SOURCE,"license":LICENSE,"summary":"BDD testing for Python (Gherkin).","install":"pip install behave"}
def template(name="example"):
    name=(name or "example").strip()
    feature=f"""Feature: {name}
  Scenario: run a simple test
    Given we have behave installed
    When we run behave
    Then tests should pass
"""
    steps="""from behave import given, when, then
@given('we have behave installed')
def step_impl(context): pass
@when('we run behave')
def step_impl2(context): context.ran=True
@then('tests should pass')
def step_impl3(context): assert context.ran
"""
    _audit("template",{"name":name}); return {"ok":True,"name":name,"feature":feature,"steps":steps}
def plan(): return {"ok":True,"steps":["pip install behave","create features/*.feature","create features/steps/*.py","run: behave"],"note":"Manual/explicit execution only."}
def check_view(): return f"BEHAVE LAYER v{VERSION} — {SOURCE} ({LICENSE}) | behave={'yes' if shutil.which('behave') else 'no'} python={'yes' if shutil.which('python') else 'no'}"
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "behave audit khali hai."
    return "behave audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)
def handle_behave_command(text, raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="behave": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="template": r=template(rest or "example"); return r["feature"]+"\n# steps.py\n"+r["steps"]
    if sub=="plan": return json.dumps(plan(), indent=2, ensure_ascii=False)
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    return f"❌ {_USAGE}"
def tool_behave(op="check", name="example"):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="template": return json.dumps(template(name), ensure_ascii=False)
        if op=="plan": return json.dumps(plan(), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ behave error: {e}"
