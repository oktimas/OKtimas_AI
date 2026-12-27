"""OpenAI Realtime Agents pattern layer v1.0
Source inspiration: openai/openai-realtime-agents (MIT, OpenAI). No upstream code copied.
Native OKTIMAS patterns: sequential handoff graph + chat-supervisor escalation + output guardrail hook.
Offline/stdlib-only.

Commands: rtagents check|graph <name>|run <name> :: <message>|history [n]|audit [n]
"""
from __future__ import annotations
import json, os, re, time, uuid
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

VERSION="1.0.0-oktimas-port"
SOURCE="https://github.com/openai/openai-realtime-agents"
LICENSE="MIT"
_DATA=Path(__file__).resolve().parent/"data"
_STATE=_DATA/"realtime_agents_state.json"
_AUDIT=_DATA/"realtime_agents_audit.jsonl"
_USAGE="rtagents: check | graph <name> | run <name> :: <message> | history [n] | audit [n]"

_SUPERVISOR: Optional[Callable[[str,str], str]] = None  # (agent_name,msg)->answer
_GUARDRAIL: Optional[Callable[[str], Dict[str,Any]]] = None
def set_supervisor(fn): global _SUPERVISOR; _SUPERVISOR=fn
def set_guardrail(fn): global _GUARDRAIL; _GUARDRAIL=fn
def state_path(): return Path(os.environ.get("OKTIMAS_RTAGENTS_STATE") or _STATE)
def audit_path(): return Path(os.environ.get("OKTIMAS_RTAGENTS_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("rtagents",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def _load():
    p=state_path()
    if p.exists():
        try:
            d=json.loads(p.read_text(encoding="utf-8"));
            if isinstance(d,dict): d.setdefault("runs",[]); d.setdefault("graphs",{}); return d
        except Exception: pass
    return {"graphs": {}, "runs":[]}
def _save(s):
    s["runs"]=(s.get("runs") or [])[-200:]; p=state_path(); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(s,indent=2,ensure_ascii=False),encoding="utf-8")

# Built-in demo graphs (handoff pattern)
GRAPHS: Dict[str, Dict[str,Any]] = {
    "simple": {
        "agents": {
            "greeter": {"instructions":"Greet user; if they want a haiku handoff to haikuWriter.","handoffs":["haikuWriter"]},
            "haikuWriter": {"instructions":"Ask topic then write a haiku.","handoffs":[]},
        },
        "entry":"greeter",
    },
    "chatSupervisor": {
        "agents": {
            "chat": {"instructions":"Handle basic chat. Escalate complex/tool tasks to supervisor.","handoffs":["supervisor"]},
            "supervisor": {"instructions":"High-intelligence supervisor resolves complex request.","handoffs":["chat"]},
        },
        "entry":"chat",
    },
}

def _ensure_graph(name:str)->Dict[str,Any]:
    s=_load(); g=s.get("graphs",{}).get(name) or GRAPHS.get(name)
    return g or {}

def graph_view(name:str)->str:
    g=_ensure_graph(name)
    if not g: return f"❌ graph not found: {name} (available: {', '.join(GRAPHS)})"
    lines=[f"RTAGENTS GRAPH {name} entry={g.get('entry')}"]
    for an,a in (g.get("agents") or {}).items():
        lines.append(f"  - {an} -> {a.get('handoffs',[])} | {a.get('instructions','')[:90]}")
    return "\n".join(lines)

def _pick_handoff(msg:str, agent:Dict[str,Any])->Optional[str]:
    hs=agent.get("handoffs") or []
    m=msg.lower()
    for h in hs:
        if h.lower() in m: return h
    if "haiku" in m and "haikuwriter" in [h.lower() for h in hs]: return "haikuWriter"
    if any(w in m for w in ["complex","tool","check","bill","refund","return","supervisor"]) and "supervisor" in hs: return "supervisor"
    return None

def run_message(graph_name:str, message:str)->Dict[str,Any]:
    g=_ensure_graph(graph_name)
    if not g: return {"ok":False,"error":f"graph not found: {graph_name}"}
    msg=str(message or "").strip()
    if not msg: return {"ok":False,"error":"message required"}
    agents=g.get("agents") or {}
    current=g.get("entry") or next(iter(agents), None)
    trace=[]; handoff=None
    # sequential handoff decision
    agent=agents.get(current,{})
    handoff=_pick_handoff(msg, agent)
    if handoff and handoff in agents:
        trace.append({"from":current,"to":handoff,"reason":"intent/handoff rule"})
        current=handoff; agent=agents.get(current,{})
    # supervisor escalation pattern
    used_supervisor=False
    if current=="supervisor" and _SUPERVISOR:
        answer=_SUPERVISOR(current,msg); used_supervisor=True
    elif current=="supervisor":
        answer=f"Supervisor handled: {_clip_local(msg,200)}"
        used_supervisor=True
    elif _SUPERVISOR and any(w in msg.lower() for w in ["complex","tool","check"]):
        answer=_SUPERVISOR("supervisor", msg); used_supervisor=True
        trace.append({"from":current,"to":"supervisor","reason":"complexity escalation"})
    else:
        answer=_default_reply(current, msg)
    # guardrail
    guard={"status":"PASS"}
    if _GUARDRAIL:
        try: guard=_GUARDRAIL(answer) or {"status":"PASS"}
        except Exception as e: guard={"status":"ERROR","error":str(e)}
    else:
        if any(b in answer.lower() for b in ["password","api key","secret"]): guard={"status":"FAIL","reason":"sensitive"}
    out={"ok":True,"graph":graph_name,"agent":current,"handoff":handoff,"used_supervisor":used_supervisor,
         "answer":answer,"guardrail":guard,"trace":trace}
    s=_load(); s.setdefault("runs",[]).append({"id":uuid.uuid4().hex[:8],"ts":time.time(),"graph":graph_name,"agent":current,"guard":guard.get("status")}); _save(s)
    _audit("run",{"graph":graph_name,"agent":current,"guard":guard.get("status")},detail=_clip_local(msg,120))
    return out

def _clip_local(v,n): s=str(v or ""); return s if len(s)<=n else s[:n]+"…"
def _default_reply(agent:str,msg:str)->str:
    if agent=="haikuWriter":
        topic=re.sub(r"(?i).*(haiku about|haiku on|haiku)\s*","",msg).strip() or "code"
        return f"{topic} flows soft\nIdeas bloom in quiet loops\nBugs fade into light"
    if agent=="greeter": return "Salam! Main greeter agent hoon. Agar aap haiku chahte hain to bolo 'haiku about <topic>'."
    return f"[{agent}] received: {_clip_local(msg,160)}"

def check_view():
    s=_load(); return f"RTAGENTS LAYER v{VERSION} — {SOURCE} ({LICENSE}) | graphs={len(GRAPHS)+len(s.get('graphs',{}))} runs={len(s.get('runs',[]))} | patterns=sequential-handoff,chat-supervisor,guardrail"
def history_view(n=10):
    s=_load(); rows=(s.get("runs") or [])[-n:]
    if not rows: return "RTAGENTS history khali hai."
    return "RTAGENTS history:\n"+"\n".join(f"  {r['id']} {r['graph']} agent={r['agent']} guard={r['guard']}" for r in reversed(rows))
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "RTAGENTS audit khali hai."
    return "RTAGENTS audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)

def handle_rtagents_command(text:str, raw:str=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("rtagents","realtime-agents","realtimeagents"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="graph": return graph_view(rest.strip() or "simple")
    if sub=="run":
        if "::" not in rest: return "❌ rtagents run <graph> :: <message>"
        name,msg=rest.split("::",1); r=run_message(name.strip(), msg.strip())
        if not r.get("ok"): return f"❌ {r.get('error')}"
        return f"RTAGENTS RUN [{r['graph']}] agent={r['agent']} guard={r['guardrail'].get('status')}\n{r['answer']}"
    if sub=="history":
        try:n=int(rest.split()[0])
        except Exception:n=10
        return history_view(n)
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    return f"❌ {_USAGE}"

def tool_rtagents(op="check", name="simple", text="", limit=10):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="graph": return graph_view(name or "simple")
        if op=="run":
            r=run_message(name or "simple", text); return json.dumps(r, ensure_ascii=False) if r.get("ok") else f"❌ {r.get('error')}"
        if op=="history": return history_view(int(limit or 10))
        if op=="audit": return audit_view(int(limit or 20))
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ rtagents error: {e}"

__all__=["VERSION","SOURCE","LICENSE","GRAPHS","set_supervisor","set_guardrail","run_message","graph_view","check_view","history_view","audit_view","handle_rtagents_command","tool_rtagents"]
