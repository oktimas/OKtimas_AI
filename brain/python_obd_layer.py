"""python-OBD adapter layer v1.0 (clean-room)
Related repo: https://github.com/brendan-w/python-OBD (GPL-2.0) — NO upstream code copied.
This adapter is original OKTIMAS code. It only provides safe info/template/plan helpers.

Commands: pyobd check|info|template|plan|audit [n]
"""
from __future__ import annotations
import json, os, shutil
from pathlib import Path
VERSION="1.0.0-oktimas-cleanroom"; SOURCE_REPO="https://github.com/brendan-w/python-OBD"
LICENSE_NOTE="Upstream python-OBD is GPL-2.0; no upstream code copied. This adapter is original."
LICENSE="MIT (this adapter)"
_DATA=Path(__file__).resolve().parent/"data"; _AUDIT=_DATA/"python_obd_audit.jsonl"
_USAGE="pyobd: check | info | template | plan | audit [n]"
def audit_path(): return Path(os.environ.get("OKTIMAS_PYOBD_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("pyobd",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def _pkg():
    try: import obd; return obd
    except Exception: return None
def info():
    obd=_pkg()
    return {"ok":True,"name":"python-OBD","source_repo":SOURCE_REPO,"license_note":LICENSE_NOTE,"summary":"OBD-II car diagnostics interface (Python).","installed":bool(obd),"install":"pip install obd (check package license/compatibility before use)"}
def template():
    code="""import obd
connection = obd.OBD()  # auto-connect
cmd = obd.commands.RPM
response = connection.query(cmd)
print(response.value)
connection.close()
"""
    _audit("template",{}); return {"ok":True,"python":code, "note":"Requires OBD-II adapter hardware; no auto-connect by this layer."}
def plan(): return {"ok":True,"steps":["install compatible OBD python package","connect ELM327/OBD-II adapter","query supported commands (RPM/SPEED/etc.)","close connection"],"note":"Manual/explicit execution only; hardware required."}
def check_view():
    obd=_pkg(); py=shutil.which("python")
    return f"PYTHON-OBD LAYER v{VERSION} — clean-room adapter ({LICENSE}) | python={'yes' if py else 'no'} obd_pkg={'yes' if obd else 'no'} | upstream GPL-2.0 NO code copied"
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "pyobd audit khali hai."
    return "pyobd audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)
def handle_pyobd_command(text, raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("pyobd","python-obd","pythonobd"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="template": return template()["python"]
    if sub=="plan": return json.dumps(plan(), indent=2, ensure_ascii=False)
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    return f"❌ {_USAGE}"
def tool_pyobd(op="check"):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="template": return json.dumps(template(), ensure_ascii=False)
        if op=="plan": return json.dumps(plan(), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ pyobd error: {e}"
