"""TestCafe adapter layer v1.0
Source repo: https://github.com/DevExpress/testcafe (MIT). No upstream code copied.
Commands: testcafe check|info|template <url>|plan <url>|audit [n]
"""
from __future__ import annotations
import json, os, shutil
from pathlib import Path
VERSION="1.0.0-oktimas-adapter"; SOURCE="https://github.com/DevExpress/testcafe"; LICENSE="MIT"
_DATA=Path(__file__).resolve().parent/"data"; _AUDIT=_DATA/"testcafe_audit.jsonl"
_USAGE="testcafe: check | info | template <url> | plan <url> | audit [n]"
def audit_path(): return Path(os.environ.get("OKTIMAS_TESTCAFE_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("testcafe",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def info(): return {"ok":True,"name":"TestCafe","source":SOURCE,"license":LICENSE,"summary":"Node.js end-to-end web testing, no WebDriver needed.","install":"npm install -g testcafe"}
def template(url="https://example.com"):
    url=(url or "https://example.com").strip()
    spec=f"""import {{ Selector }} from 'testcafe';
fixture('Example').page({url!r});
test('title check', async t => {{
  await t.expect(Selector('h1').innerText).contains('Example');
}});
"""
    _audit("template",{"url":url}); return {"ok":True,"url":url,"spec":spec}
def plan(url="https://example.com"): return {"ok":True,"url":url,"steps":["npm i -g testcafe","save test file","run: testcafe chrome test.js"],"note":"Manual/explicit execution only."}
def check_view():
    npx=shutil.which("npx") or shutil.which("npx.cmd"); tc=shutil.which("testcafe") or shutil.which("testcafe.cmd")
    return f"TESTCAFE LAYER v{VERSION} — {SOURCE} ({LICENSE}) | npx={'yes' if npx else 'no'} testcafe={'yes' if tc else 'no'}"
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "testcafe audit khali hai."
    return "testcafe audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)
def handle_testcafe_command(text, raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="testcafe": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="template": return template(rest or "https://example.com")["spec"]
    if sub=="plan": return json.dumps(plan(rest or "https://example.com"), indent=2, ensure_ascii=False)
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    return f"❌ {_USAGE}"
def tool_testcafe(op="check", url="https://example.com"):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="template": return json.dumps(template(url), ensure_ascii=False)
        if op=="plan": return json.dumps(plan(url), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ testcafe error: {e}"
