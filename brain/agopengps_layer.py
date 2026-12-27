"""AgOpenGPS adapter layer v1.0
Source repo: https://github.com/AgOpenGPS-Official/AgOpenGPS (Apache-2.0).
No upstream source code copied; OKTIMAS adapter/helper.
Commands: agopengps check|info|plan|audit [n]
"""
from __future__ import annotations
import json, os, shutil
from pathlib import Path
VERSION="1.0.0-oktimas-adapter"; SOURCE="https://github.com/AgOpenGPS-Official/AgOpenGPS"; LICENSE="Apache-2.0"
_DATA=Path(__file__).resolve().parent/"data"; _AUDIT=_DATA/"agopengps_audit.jsonl"
_USAGE="agopengps: check | info | plan | audit [n]"
def audit_path(): return Path(os.environ.get("OKTIMAS_AGOPENGPS_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("agopengps",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def info(): return {"ok":True,"name":"AgOpenGPS","source":SOURCE,"license":LICENSE,"summary":"Precision agriculture guidance (GPS/RTK/section control).","platform":"Windows/.NET"}
def plan(): return {"ok":True,"steps":["download/build AgOpenGPS release","connect GPS/RTK/steer hardware as needed","configure vehicle/field settings","use AOG for guidance/mapping"],"note":"Manual/explicit operation only."}
def check_view(): return f"AGOPENGPS LAYER v{VERSION} — {SOURCE} ({LICENSE}) | dotnet={'yes' if shutil.which('dotnet') else 'no'}"
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    return "agopengps audit khali hai." if not rows else "agopengps audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)
def handle_agopengps_command(text, raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("agopengps","aog"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="plan": return json.dumps(plan(), indent=2, ensure_ascii=False)
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    return f"❌ {_USAGE}"
def tool_agopengps(op="check"):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="plan": return json.dumps(plan(), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ agopengps error: {e}"
