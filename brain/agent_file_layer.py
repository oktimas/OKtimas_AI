"""Agent File (.af) layer v1.0 — brain/agent_file_layer.py

Feature adopted: letta-ai/agent-file (Apache-2.0). No upstream code copied.
Implements a native .af (JSON) import/export/validate/summarize layer for
OKTIMAS stateful agents (system prompt, memory blocks, tools, model config, messages).

Commands: agentfile check|validate <path>|load <path>|export <name> :: <outpath>|summary <path>|history [n]|audit [n]
"""
from __future__ import annotations
import json, os, time, uuid, re
from pathlib import Path
from typing import Any, Dict, List, Optional

VERSION="1.0.0-oktimas-port"
SOURCE="https://github.com/letta-ai/agent-file"
LICENSE="Apache-2.0"
_DATA=Path(__file__).resolve().parent/"data"
_STATE=_DATA/"agent_file_state.json"
_AUDIT=_DATA/"agent_file_audit.jsonl"
_USAGE="agentfile: check | validate <path> | load <path> | export <name> :: <outpath> | summary <path> | history [n] | audit [n]"

REQUIRED_TOP=["schema_version","agent"]
AGENT_KEYS=["name","system","tools","memory_blocks","messages","model_config"]

def state_path(): return Path(os.environ.get("OKTIMAS_AGENTFILE_STATE") or _STATE)
def audit_path(): return Path(os.environ.get("OKTIMAS_AGENTFILE_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("agentfile",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def _load_state():
    p=state_path()
    if p.exists():
        try:
            d=json.loads(p.read_text(encoding="utf-8"));
            if isinstance(d,dict): d.setdefault("runs",[]); return d
        except Exception: pass
    return {"runs":[]}
def _save_state(s):
    s["runs"]=(s.get("runs") or [])[-200:]; p=state_path(); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(s,indent=2,ensure_ascii=False),encoding="utf-8")
def _clip(v,n=2000): s=str(v or ""); return s if len(s)<=n else s[:n]+"…"

def _read_json(path:str)->Dict[str,Any]:
    p=Path(path)
    data=json.loads(p.read_text(encoding="utf-8"))
    if not isinstance(data, dict): raise ValueError("agent file must be a JSON object")
    return data

def validate_af(data:Dict[str,Any])->Dict[str,Any]:
    errs=[]; warns=[]
    for k in REQUIRED_TOP:
        if k not in data: errs.append(f"missing top-level key: {k}")
    agent=data.get("agent")
    if not isinstance(agent, dict):
        errs.append("agent must be an object")
        agent={}
    for k in ["name","system"]:
        if k not in agent: warns.append(f"agent.{k} missing")
    if "memory_blocks" in agent and not isinstance(agent.get("memory_blocks"), list): errs.append("agent.memory_blocks must be list")
    if "tools" in agent and not isinstance(agent.get("tools"), list): errs.append("agent.tools must be list")
    if "messages" in agent and not isinstance(agent.get("messages"), list): errs.append("agent.messages must be list")
    if "model_config" in agent and not isinstance(agent.get("model_config"), dict): errs.append("agent.model_config must be object")
    return {"ok": len(errs)==0, "errors": errs, "warnings": warns}

def summarize_af(data:Dict[str,Any])->Dict[str,Any]:
    a=data.get("agent") or {}
    mem=a.get("memory_blocks") or []
    tools=a.get("tools") or []
    msgs=a.get("messages") or []
    return {
        "ok": True,
        "schema_version": data.get("schema_version"),
        "name": a.get("name"),
        "system_chars": len(str(a.get("system") or "")),
        "memory_blocks": len(mem),
        "tools": len(tools),
        "messages": len(msgs),
        "model": (a.get("model_config") or {}).get("model") or (a.get("model_config") or {}).get("model_name"),
    }

def load_af(path:str)->Dict[str,Any]:
    data=_read_json(path); v=validate_af(data); s=_load_state()
    s.setdefault("runs",[]).append({"id":uuid.uuid4().hex[:8],"ts":time.time(),"op":"load","path":_clip(path,200),"ok":v["ok"]}); _save_state(s)
    _audit("load",{"path":_clip(path,120),"ok":v["ok"]})
    return {"ok": v["ok"], "validation": v, "summary": summarize_af(data), "data": data}

def export_af(name:str, outpath:str, system:str="", memory_blocks:Optional[List[Dict[str,Any]]]=None, tools:Optional[List[Dict[str,Any]]]=None, messages:Optional[List[Dict[str,Any]]]=None, model_config:Optional[Dict[str,Any]]=None)->Dict[str,Any]:
    name=(name or "oktimas-agent").strip()
    out=Path(outpath)
    out.parent.mkdir(parents=True, exist_ok=True)
    doc={
        "schema_version": "oktimas-af-1.0",
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "source": {"project":"OKTIMAS","format":"agent-file-inspired","upstream":SOURCE},
        "agent":{
            "name":name,
            "system": system or f"You are {name}, a helpful stateful OKTIMAS agent.",
            "memory_blocks": memory_blocks or [{"label":"persona","value":f"I am {name}."},{"label":"human","value":"User is Hassan."}],
            "tools": tools or [],
            "messages": messages or [],
            "model_config": model_config or {"model":"local/oktimas","context_window":8192},
            "metadata":{"exported_by":"OKTIMAS agent_file_layer","license":LICENSE},
        }
    }
    v=validate_af(doc)
    out.write_text(json.dumps(doc, indent=2, ensure_ascii=False), encoding="utf-8")
    s=_load_state(); s.setdefault("runs",[]).append({"id":uuid.uuid4().hex[:8],"ts":time.time(),"op":"export","name":name,"path":str(out)}); _save_state(s)
    _audit("export",{"name":name,"path":_clip(str(out),120)})
    return {"ok":True,"path":str(out),"validation":v,"summary":summarize_af(doc)}

def check_view():
    s=_load_state(); return f"AGENT FILE LAYER v{VERSION} — {SOURCE} ({LICENSE}) | runs={len(s.get('runs',[]))} | supports=validate/load/export/summary (.af json)"
def history_view(n=10):
    s=_load_state(); rows=(s.get("runs") or [])[-n:]
    if not rows: return "AGENTFILE history khali hai."
    lines=["AGENTFILE history:"]
    for r in reversed(rows): lines.append(f"  {r['id']} {r['op']} {r.get('name') or r.get('path','')}")
    return "\n".join(lines)
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "AGENTFILE audit khali hai."
    return "AGENTFILE audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)

def handle_agentfile_command(text:str, raw:str=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("agentfile","af"): return None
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
    if sub in ("validate","summary","load"):
        if not rest.strip(): return f"❌ agentfile {sub} <path>"
        try:
            data=_read_json(rest.strip())
        except Exception as e: return f"❌ agentfile read error: {e}"
        if sub=="validate":
            v=validate_af(data); return f"AGENTFILE VALIDATE ok={v['ok']} errors={v['errors']} warnings={v['warnings']}"
        if sub=="summary":
            return "AGENTFILE SUMMARY " + json.dumps(summarize_af(data), ensure_ascii=False)
        r=load_af(rest.strip()); return "AGENTFILE LOAD " + json.dumps({"ok":r["ok"],"summary":r["summary"],"errors":r["validation"]["errors"]}, ensure_ascii=False)
    if sub=="export":
        if "::" not in rest: return "❌ agentfile export <name> :: <outpath>"
        name,outp=rest.split("::",1)
        try: r=export_af(name.strip(), outp.strip())
        except Exception as e: return f"❌ agentfile export error: {e}"
        return f"AGENTFILE EXPORT ok name={name.strip()} path={r['path']}"
    return f"❌ {_USAGE}"

def tool_agentfile(op="check", name="", path="", text="", limit=10):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="history": return history_view(int(limit or 10))
        if op=="audit": return audit_view(int(limit or 20))
        if op=="validate":
            return json.dumps(validate_af(_read_json(path)), ensure_ascii=False)
        if op=="summary":
            return json.dumps(summarize_af(_read_json(path)), ensure_ascii=False)
        if op=="load":
            r=load_af(path); return json.dumps({"ok":r["ok"],"summary":r["summary"],"validation":r["validation"]}, ensure_ascii=False)
        if op=="export":
            r=export_af(name or "oktimas-agent", path or str(_DATA/"oktimas-agent.af"), system=text)
            return json.dumps({"ok":r["ok"],"path":r["path"],"summary":r["summary"]}, ensure_ascii=False)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ agentfile error: {e}"

__all__=["VERSION","SOURCE","LICENSE","validate_af","summarize_af","load_af","export_af","check_view","history_view","audit_view","handle_agentfile_command","tool_agentfile"]
