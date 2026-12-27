"""Newman adapter layer v1.0
Source repo: https://github.com/postmanlabs/newman (Apache-2.0). No upstream code copied.
Extends existing empire_postmanlabs_newman_integration.
Commands: newman check|info|plan <collection.json>|audit [n]
"""
from __future__ import annotations
import json, os, shutil
from pathlib import Path
VERSION="1.0.0-oktimas-adapter"; SOURCE="https://github.com/postmanlabs/newman"; LICENSE="Apache-2.0"
_DATA=Path(__file__).resolve().parent/"data"; _AUDIT=_DATA/"newman_audit.jsonl"
_USAGE="newman: check | info | plan <collection.json> | audit [n]"
def audit_path(): return Path(os.environ.get("OKTIMAS_NEWMAN_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("newman",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def info(): return {"ok":True,"name":"Newman","source":SOURCE,"license":LICENSE,"summary":"CLI runner for Postman collections.","install":"npm install -g newman"}
def plan(collection="collection.json"): 
    collection=(collection or "collection.json").strip()
    cmd=f"newman run {collection}"
    _audit("plan",{"collection":collection}); return {"ok":True,"collection":collection,"command":cmd,"note":"Manual/explicit execution only."}
def check_view():
    n=shutil.which("newman") or shutil.which("newman.cmd"); npx=shutil.which("npx") or shutil.which("npx.cmd")
    return f"NEWMAN LAYER v{VERSION} — {SOURCE} ({LICENSE}) | newman={'yes' if n else 'no'} npx={'yes' if npx else 'no'}"
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "newman audit khali hai."
    return "newman audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)
def handle_newman_command(text, raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="newman": return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="plan": return json.dumps(plan(rest or "collection.json"), indent=2, ensure_ascii=False)
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    return f"❌ {_USAGE}"
def tool_newman(op="check", collection="collection.json"):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="plan": return json.dumps(plan(collection), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ newman error: {e}"
