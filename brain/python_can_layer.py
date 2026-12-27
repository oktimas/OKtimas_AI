"""python-can adapter layer v1.0
Source repo: https://github.com/hardbyte/python-can (LGPL-3.0).
No upstream source code copied; OKTIMAS adapter/helper.
Commands: pycan check|info|template|plan|audit [n]
"""
from __future__ import annotations
import json, os, shutil
from pathlib import Path
VERSION="1.0.0-oktimas-adapter"; SOURCE="https://github.com/hardbyte/python-can"; LICENSE="LGPL-3.0"
_DATA=Path(__file__).resolve().parent/"data"; _AUDIT=_DATA/"python_can_audit.jsonl"
_USAGE="pycan: check | info | template | plan | audit [n]"
def audit_path(): return Path(os.environ.get("OKTIMAS_PYCAN_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("pycan",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def _pkg():
    try: import can; return can
    except Exception: return None
def info():
    can=_pkg()
    return {"ok":True,"name":"python-can","source":SOURCE,"license":LICENSE,"summary":"Python CAN bus interface (SocketCAN, PCAN, etc.).","installed":bool(can),"version":getattr(can,'__version__',None) if can else None,"install":"pip install python-can"}
def template():
    code="""import can
bus = can.interface.Bus(channel='vcan0', bustype='socketcan')
msg = can.Message(arbitration_id=0x123, data=[1,2,3], is_extended_id=False)
bus.send(msg)
bus.shutdown()
"""
    _audit("template",{}); return {"ok":True,"python":code}
def plan(): return {"ok":True,"steps":["pip install python-can","configure CAN interface/channel","send/receive can.Message via can.interface.Bus"],"note":"Hardware/interface required for real bus; no auto send by adapter."}
def check_view():
    can=_pkg(); py=shutil.which("python")
    return f"PYTHON-CAN LAYER v{VERSION} — {SOURCE} ({LICENSE}) | python={'yes' if py else 'no'} python_can={'yes' if can else 'no'}"
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "pycan audit khali hai."
    return "pycan audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)
def handle_pycan_command(text, raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("pycan","python-can","pythoncan"): return None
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
def tool_pycan(op="check"):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="template": return json.dumps(template(), ensure_ascii=False)
        if op=="plan": return json.dumps(plan(), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ pycan error: {e}"
