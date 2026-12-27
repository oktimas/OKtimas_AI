"""Agent Lightning pattern layer v1.0
Source inspiration: microsoft/agent-lightning (MIT). No upstream code copied.
Native OKTIMAS lightweight rollout/trace/reward layer: capture agent spans,
score rewards, aggregate trajectories, export training/eval JSONL.
Offline stdlib-only.

Commands: agl check|start <name>|span <rollout> :: <event>|reward <rollout> <score>|end <rollout>|show <rollout>|export <path>|history [n]|audit [n]
"""
from __future__ import annotations
import json, os, time, uuid, re
from pathlib import Path
from typing import Any, Dict, List, Optional

VERSION="1.0.0-oktimas-port"
SOURCE="https://github.com/microsoft/agent-lightning"
LICENSE="MIT"
_DATA=Path(__file__).resolve().parent/"data"
_STATE=_DATA/"agent_lightning_state.json"
_AUDIT=_DATA/"agent_lightning_audit.jsonl"
_USAGE=("agl: check | start <name> | span <rollout> :: <event> | reward <rollout> <score> | "
        "end <rollout> | show <rollout> | export <path> | history [n] | audit [n]")

def state_path(): return Path(os.environ.get("OKTIMAS_AGL_STATE") or _STATE)
def audit_path(): return Path(os.environ.get("OKTIMAS_AGL_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("agl",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def _load():
    p=state_path()
    if p.exists():
        try:
            d=json.loads(p.read_text(encoding="utf-8"));
            if isinstance(d,dict): d.setdefault("rollouts",{}); d.setdefault("runs",[]); return d
        except Exception: pass
    return {"rollouts":{}, "runs":[]}
def _save(s):
    # keep bounded
    runs=s.get("runs") or []; s["runs"]=runs[-300:]
    ros=s.get("rollouts") or {}
    if len(ros)>200:
        for k in list(ros.keys())[:len(ros)-200]: ros.pop(k,None)
    p=state_path(); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(s,indent=2,ensure_ascii=False),encoding="utf-8")
def _clip(v,n=2000): s=str(v or ""); return s if len(s)<=n else s[:n]+"…"

def start_rollout(name:str)->Dict[str,Any]:
    s=_load(); rid=uuid.uuid4().hex[:10]
    rec={"id":rid,"name":_clip(name,120),"status":"running","started":time.time(),"ended":None,
         "spans":[],"reward":None,"meta":{}}
    s["rollouts"][rid]=rec
    s.setdefault("runs",[]).append({"id":rid,"ts":rec["started"],"op":"start","name":name})
    _save(s); _audit("start",{"rollout":rid,"name":name})
    return {"ok":True,"rollout":rid,"name":name}

def add_span(rollout:str, event:str, kind:str="event", data:Optional[Dict[str,Any]]=None)->Dict[str,Any]:
    s=_load(); r=s["rollouts"].get(rollout)
    if not r: return {"ok":False,"error":f"rollout not found: {rollout}"}
    span={"i":len(r.get("spans",[]))+1,"ts":time.time(),"kind":kind,"event":_clip(event,1000),"data":data or {}}
    r.setdefault("spans",[]).append(span); _save(s); _audit("span",{"rollout":rollout,"kind":kind})
    return {"ok":True,"rollout":rollout,"span":span["i"]}

def set_reward(rollout:str, score:float, reason:str="")->Dict[str,Any]:
    s=_load(); r=s["rollouts"].get(rollout)
    if not r: return {"ok":False,"error":f"rollout not found: {rollout}"}
    try: score=float(score)
    except Exception: return {"ok":False,"error":"score must be number"}
    r["reward"]={"score":score,"reason":_clip(reason,500),"ts":time.time()}; _save(s)
    _audit("reward",{"rollout":rollout,"score":score})
    return {"ok":True,"rollout":rollout,"reward":r["reward"]}

def end_rollout(rollout:str, status:str="done")->Dict[str,Any]:
    s=_load(); r=s["rollouts"].get(rollout)
    if not r: return {"ok":False,"error":f"rollout not found: {rollout}"}
    r["status"]=status; r["ended"]=time.time(); _save(s); _audit("end",{"rollout":rollout,"status":status})
    return {"ok":True,"rollout":rollout,"status":status,"spans":len(r.get("spans",[])),"reward":r.get("reward")}

def show_rollout(rollout:str)->Dict[str,Any]:
    s=_load(); r=s["rollouts"].get(rollout)
    if not r: return {"ok":False,"error":f"rollout not found: {rollout}"}
    return {"ok":True,"rollout":r}

def export_jsonl(path:str)->Dict[str,Any]:
    s=_load(); rows=[]
    for rid,r in (s.get("rollouts") or {}).items():
        rows.append({"rollout_id":rid,"name":r.get("name"),"status":r.get("status"),
                     "reward":(r.get("reward") or {}).get("score"),"spans":r.get("spans",[]),
                     "started":r.get("started"),"ended":r.get("ended")})
    out=Path(path); out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        for row in rows: f.write(json.dumps(row, ensure_ascii=False) + "\n")
    _audit("export",{"path":_clip(str(out),120),"rows":len(rows)})
    return {"ok":True,"path":str(out),"rows":len(rows)}

def check_view():
    s=_load(); ros=s.get("rollouts") or {}
    done=sum(1 for r in ros.values() if r.get("status")=="done")
    return f"AGENT LIGHTNING LAYER v{VERSION} — {SOURCE} ({LICENSE}) | rollouts={len(ros)} done={done} runs={len(s.get('runs',[]))} | captures=spans,rewards,trajectories,export-jsonl"
def history_view(n=10):
    s=_load(); rows=(s.get("runs") or [])[-n:]
    if not rows: return "AGL history khali hai."
    lines=["AGL history:"]; [lines.append(f"  {r['id']} {r['op']} {r.get('name','')}") for r in reversed(rows)]; return "\n".join(lines)
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "AGL audit khali hai."
    return "AGL audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)

def handle_agl_command(text:str, raw:str=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("agl","agentlightning","agent-lightning"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="history":
        try:n=int(rest.split()[0])
        except Exception:n=10
        return history_view(n)
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    if sub=="start":
        if not rest.strip(): return "❌ agl start <name>"
        r=start_rollout(rest.strip()); return f"AGL START rollout={r['rollout']} name={r['name']}"
    if sub=="span":
        if "::" not in rest: return "❌ agl span <rollout> :: <event>"
        rid,ev=rest.split("::",1); r=add_span(rid.strip(), ev.strip())
        return f"AGL SPAN rollout={r['rollout']} span={r['span']}" if r.get("ok") else f"❌ {r.get('error')}"
    if sub=="reward":
        bits=rest.split()
        if len(bits)<2: return "❌ agl reward <rollout> <score> [reason]"
        rid,score=bits[0],bits[1]; reason=" ".join(bits[2:])
        r=set_reward(rid, float(score), reason)
        return f"AGL REWARD rollout={rid} score={score}" if r.get("ok") else f"❌ {r.get('error')}"
    if sub=="end":
        rid=rest.strip();
        if not rid: return "❌ agl end <rollout>"
        r=end_rollout(rid); return f"AGL END rollout={rid} spans={r.get('spans')} reward={r.get('reward')}" if r.get("ok") else f"❌ {r.get('error')}"
    if sub=="show":
        r=show_rollout(rest.strip());
        if not r.get("ok"): return f"❌ {r.get('error')}"
        ro=r["rollout"]; return f"AGL SHOW {ro['id']} name={ro['name']} status={ro['status']} spans={len(ro.get('spans',[]))} reward={ro.get('reward')}"
    if sub=="export":
        if not rest.strip(): return "❌ agl export <path>"
        r=export_jsonl(rest.strip()); return f"AGL EXPORT rows={r['rows']} path={r['path']}" if r.get("ok") else f"❌ {r.get('error')}"
    return f"❌ {_USAGE}"

def tool_agl(op="check", name="", rollout="", text="", score=0.0, path="", limit=10):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="start": r=start_rollout(name or "rollout"); return json.dumps(r, ensure_ascii=False)
        if op=="span": r=add_span(rollout, text); return json.dumps(r, ensure_ascii=False)
        if op=="reward": r=set_reward(rollout, float(score), text); return json.dumps(r, ensure_ascii=False)
        if op=="end": r=end_rollout(rollout); return json.dumps(r, ensure_ascii=False)
        if op=="show": r=show_rollout(rollout); return json.dumps(r, ensure_ascii=False)
        if op=="export": r=export_jsonl(path or str(_DATA/"agl_export.jsonl")); return json.dumps(r, ensure_ascii=False)
        if op=="history": return history_view(int(limit or 10))
        if op=="audit": return audit_view(int(limit or 20))
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ agl error: {e}"

__all__=["VERSION","SOURCE","LICENSE","start_rollout","add_span","set_reward","end_rollout","show_rollout","export_jsonl","check_view","history_view","audit_view","handle_agl_command","tool_agl"]
