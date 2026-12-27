"""Agent Starter Pack Layer v1.0 — brain/agent_starter_pack_layer.py

Source inspiration: GoogleCloudPlatform/agent-starter-pack (Apache-2.0).
Upstream repo archived/redirected to google/agents-cli; no upstream code
copied. This is an OKTIMAS-native "agent starter" capability:
production-readiness templates/checklists for agent projects (scaffold,
CI/CD, eval, observability, safety) — offline, stdlib-only.

Commands (`agentpack ...`): check | templates | scaffold <name> | checklist <name> | history [n] | audit [n]
"""
from __future__ import annotations
import json, os, time, uuid, re
from pathlib import Path
from typing import Any, Dict, List, Optional

VERSION="1.0.0-oktimas-port"
SOURCE="https://github.com/GoogleCloudPlatform/agent-starter-pack"
LICENSE="Apache-2.0"
_DATA=Path(__file__).resolve().parent/"data"
_STATE=_DATA/"agent_starter_pack_state.json"
_AUDIT=_DATA/"agent_starter_pack_audit.jsonl"
_USAGE="agentpack: check | templates | scaffold <name> | checklist <name> | history [n] | audit [n]"

TEMPLATES: Dict[str, Dict[str, Any]] = {
    "basic-agent": {"files":["agent.py","README.md","tests/test_agent.py","pyproject.toml"],"desc":"Minimal agent skeleton"},
    "tool-agent": {"files":["agent.py","tools.py","README.md","tests/test_tools.py",".env.example"],"desc":"Agent with tool registry"},
    "rag-agent": {"files":["agent.py","ingest.py","retriever.py","eval.py","README.md"],"desc":"RAG agent skeleton"},
    "prod-agent": {"files":["agent.py","tools.py","observability.py","eval.py","Dockerfile","README.md",".github/workflows/ci.yml"],"desc":"Production-ready agent skeleton"},
}
CHECKLISTS: Dict[str, List[str]] = {
    "cicd": ["lint+format","unit tests","integration/eval tests","secret scan","build artifact","deploy staging","smoke test","deploy prod"],
    "observability": ["structured logs","trace IDs","latency/cost metrics","tool-call audit","error alerts","dashboard"],
    "eval": ["golden test set","task success metric","regression gate","hallucination/safety checks","cost/latency budget"],
    "safety": ["approval tiers for risky actions","secrets in vault/env only","audit log append-only","prompt-injection defense","kill switch"],
}

def state_path(): return Path(os.environ.get("OKTIMAS_AGENTPACK_STATE") or _STATE)
def audit_path(): return Path(os.environ.get("OKTIMAS_AGENTPACK_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("agentpack",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def _load():
    p=state_path()
    if p.exists():
        try:
            d=json.loads(p.read_text(encoding="utf-8"));
            if isinstance(d,dict): d.setdefault("runs",[]); return d
        except Exception: pass
    return {"runs":[]}
def _save(s):
    s["runs"]=(s.get("runs") or [])[-300:]; p=state_path(); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(s,indent=2,ensure_ascii=False),encoding="utf-8")

def scaffold(name:str)->Dict[str,Any]:
    t=TEMPLATES.get((name or "").strip().lower())
    if not t: return {"ok":False,"error":f"unknown template: {name}","available":list(TEMPLATES)}
    s=_load(); s.setdefault("runs",[]).append({"id":uuid.uuid4().hex[:8],"ts":time.time(),"op":"scaffold","name":name}); _save(s)
    _audit("scaffold",{"name":name})
    return {"ok":True,"name":name,"desc":t["desc"],"files":t["files"]}

def checklist(name:str)->Dict[str,Any]:
    c=CHECKLISTS.get((name or "").strip().lower())
    if not c: return {"ok":False,"error":f"unknown checklist: {name}","available":list(CHECKLISTS)}
    _audit("checklist",{"name":name}); return {"ok":True,"name":name,"items":c}

def check_view():
    return f"AGENT STARTER PACK LAYER v{VERSION} — {SOURCE} ({LICENSE}) | templates={len(TEMPLATES)} checklists={len(CHECKLISTS)} | note=upstream archived/redirected to google/agents-cli; native template layer"
def history_view(n=10):
    s=_load(); rows=(s.get("runs") or [])[-n:]
    if not rows: return "AGENTPACK history khali hai."
    lines=["AGENTPACK history:"]
    for r in reversed(rows): lines.append(f"  {r['id']} {r['op']} {r.get('name','')}")
    return "\n".join(lines)
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "AGENTPACK audit khali hai."
    return "AGENTPACK audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')}" for r in rows)

def handle_agentpack_command(text:str, raw:str=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("agentpack","agent-starter-pack","starterpack"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="templates": return "AGENTPACK templates:\n" + "\n".join(f"  - {k}: {v['desc']}" for k,v in TEMPLATES.items())
    if sub=="scaffold":
        r=scaffold(rest.strip() or "basic-agent")
        if not r.get("ok"): return f"❌ {r.get('error')} available={r.get('available')}"
        return f"AGENTPACK SCAFFOLD {r['name']} — {r['desc']}\n" + "\n".join(f"  - {f}" for f in r["files"])
    if sub=="checklist":
        r=checklist(rest.strip() or "safety")
        if not r.get("ok"): return f"❌ {r.get('error')} available={r.get('available')}"
        return f"AGENTPACK CHECKLIST {r['name']}\n" + "\n".join(f"  - [ ] {i}" for i in r["items"])
    if sub=="history":
        try:n=int(rest.split()[0])
        except Exception:n=10
        return history_view(n)
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    return f"❌ {_USAGE}"

def tool_agentpack(op="check", name="", limit=10):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="templates": return json.dumps({k:v["desc"] for k,v in TEMPLATES.items()}, ensure_ascii=False)
        if op=="scaffold":
            r=scaffold(name or "basic-agent"); return json.dumps(r, ensure_ascii=False)
        if op=="checklist":
            r=checklist(name or "safety"); return json.dumps(r, ensure_ascii=False)
        if op=="history": return history_view(int(limit or 10))
        if op=="audit": return audit_view(int(limit or 20))
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ agentpack error: {e}"

__all__=["VERSION","SOURCE","LICENSE","TEMPLATES","CHECKLISTS","scaffold","checklist","check_view","history_view","audit_view","handle_agentpack_command","tool_agentpack"]
