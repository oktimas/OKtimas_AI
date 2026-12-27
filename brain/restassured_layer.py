"""REST Assured adapter layer v1.0
Source repo: https://github.com/rest-assured/rest-assured (Apache-2.0). No upstream code copied.
Commands: restassured check|info|template <url>|plan|audit [n]
"""
from __future__ import annotations
import json, os, shutil
from pathlib import Path
VERSION="1.0.0-oktimas-adapter"; SOURCE="https://github.com/rest-assured/rest-assured"; LICENSE="Apache-2.0"
_DATA=Path(__file__).resolve().parent/"data"; _AUDIT=_DATA/"restassured_audit.jsonl"
_USAGE="restassured: check | info | template <url> | plan | audit [n]"
def audit_path(): return Path(os.environ.get("OKTIMAS_RESTASSURED_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("restassured",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def info(): return {"ok":True,"name":"REST Assured","source":SOURCE,"license":LICENSE,"summary":"Java DSL for testing REST APIs.","install":"add io.rest-assured:rest-assured test dependency"}
def template(url="https://example.com"):
    url=(url or "https://example.com").strip()
    code=f"""import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

public class ApiTest {{
  @org.junit.Test
  public void testGet() {{
    given().when().get("{url}").then().statusCode(200);
  }}
}}
"""
    _audit("template",{"url":url}); return {"ok":True,"url":url,"java":code}
def plan(): return {"ok":True,"steps":["add rest-assured test dependency (Maven/Gradle)","write JUnit/TestNG test","run mvn test / gradle test"],"note":"Manual/explicit execution only."}
def check_view():
    java=shutil.which("java"); mvn=shutil.which("mvn") or shutil.which("mvn.cmd")
    return f"REST-ASSURED LAYER v{VERSION} — {SOURCE} ({LICENSE}) | java={'yes' if java else 'no'} mvn={'yes' if mvn else 'no'}"
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "restassured audit khali hai."
    return "restassured audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)
def handle_restassured_command(text, raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("restassured","rest-assured"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="template": return template(rest or "https://example.com")["java"]
    if sub=="plan": return json.dumps(plan(), indent=2, ensure_ascii=False)
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    return f"❌ {_USAGE}"
def tool_restassured(op="check", url="https://example.com"):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="template": return json.dumps(template(url), ensure_ascii=False)
        if op=="plan": return json.dumps(plan(), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ restassured error: {e}"
