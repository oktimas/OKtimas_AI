"""Gemini Fullstack LangGraph Quickstart pattern layer v1.0
Source inspiration: google-gemini/gemini-fullstack-langgraph-quickstart (Apache-2.0).
No upstream code copied. Native OKTIMAS research-graph pattern:
generate queries -> research -> reflect gaps -> iterate -> finalize with citations.
Offline deterministic mode + optional LLM/search hooks.
Commands: gresearch check|run <query> [loops]|history [n]|audit [n]
"""
from __future__ import annotations
import json, os, re, time, uuid
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

VERSION="1.0.0-oktimas-port"
SOURCE="https://github.com/google-gemini/gemini-fullstack-langgraph-quickstart"
LICENSE="Apache-2.0"
_DATA=Path(__file__).resolve().parent/"data"
_STATE=_DATA/"gemini_research_graph_state.json"
_AUDIT=_DATA/"gemini_research_graph_audit.jsonl"
_USAGE="gresearch: check | run <query> [loops] | history [n] | audit [n]"

_LLM: Optional[Callable[[str], str]] = None
_SEARCH: Optional[Callable[[str], List[Dict[str,str]]]] = None
def set_llm(fn): global _LLM; _LLM=fn
def set_search(fn): global _SEARCH; _SEARCH=fn
def state_path(): return Path(os.environ.get("OKTIMAS_GRESEARCH_STATE") or _STATE)
def audit_path(): return Path(os.environ.get("OKTIMAS_GRESEARCH_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("gresearch",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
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
    s["runs"]=(s.get("runs") or [])[-200:]; p=state_path(); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(s,indent=2,ensure_ascii=False),encoding="utf-8")
def _clip(v,n=4000): s=str(v or ""); return s if len(s)<=n else s[:n]+"…"

def generate_queries(question:str)->List[str]:
    q=_clip(question,500).strip()
    if _LLM:
        try:
            out=_LLM("Generate 3 web search queries for: "+q)
            qs=[x.strip("-* 0123456789.") for x in out.splitlines() if x.strip()]
            if qs: return qs[:3]
        except Exception: pass
    words=[w for w in re.findall(r"[A-Za-z0-9]+", q) if len(w)>2]
    base=" ".join(words[:8]) or q
    return [base, base+" latest facts", base+" overview sources"][:3]

def web_research(query:str)->List[Dict[str,str]]:
    if _SEARCH:
        try:
            rows=_SEARCH(query) or []
            return [{"title":_clip(r.get("title",query),120),"url":_clip(r.get("url",""),300),"snippet":_clip(r.get("snippet",query),400)} for r in rows[:3]]
        except Exception: pass
    # offline deterministic stub (no network) - marks as local evidence
    return [{"title":f"Local note: {query[:60]}","url":"local://memory","snippet":f"Offline research stub for '{query[:120]}'. Connect search hook for live web."}]

def reflect(question:str, notes:List[Dict[str,str]])->Dict[str,Any]:
    joined=" ".join(n.get("snippet","") for n in notes).lower()
    qwords=[w.lower() for w in re.findall(r"[A-Za-z0-9]+", question) if len(w)>3]
    missing=[w for w in qwords if w not in joined][:3]
    return {"sufficient": len(missing)==0 or len(notes)>=3, "gaps": missing}

def finalize(question:str, notes:List[Dict[str,str]])->Dict[str,Any]:
    cites=[]; seen=set()
    for n in notes:
        u=n.get("url",""); 
        if u and u not in seen: seen.add(u); cites.append({"title":n.get("title",""),"url":u})
    if _LLM:
        try:
            ctx="\n".join(f"- {n['title']}: {n['snippet']}" for n in notes[:6])
            ans=_LLM(f"Answer with citations.\nQuestion:{question}\nSources:\n{ctx}")
            if ans.strip(): return {"answer":_clip(ans.strip(),3000),"citations":cites[:6]}
        except Exception: pass
    answer = f"Research summary for: {question}\n" + "\n".join(f"- {n['snippet']}" for n in notes[:4])
    return {"answer":_clip(answer,3000),"citations":cites[:6]}

def run_research(question:str, max_loops:int=2)->Dict[str,Any]:
    q=_clip(question,1000).strip()
    if not q: return {"ok":False,"error":"question required"}
    max_loops=max(1,min(int(max_loops or 2),5))
    notes:List[Dict[str,str]]=[]; loops=0; gaps=[]
    queries=generate_queries(q)
    for loop in range(max_loops):
        loops=loop+1
        for qu in queries:
            notes.extend(web_research(qu))
        # dedupe by url+title
        uniq=[]; seen=set()
        for n in notes:
            k=(n.get("url"),n.get("title"))
            if k in seen: continue
            seen.add(k); uniq.append(n)
        notes=uniq
        r=reflect(q, notes); gaps=r.get("gaps",[])
        if r.get("sufficient"): break
        queries=[q+" "+g for g in gaps] or [q+" more details"]
    fin=finalize(q, notes)
    out={"ok":True,"question":q,"loops":loops,"queries":queries,"notes":notes[:8],
         "gaps":gaps,"answer":fin["answer"],"citations":fin["citations"],"source":LICENSE}
    s=_load(); s.setdefault("runs",[]).append({"id":uuid.uuid4().hex[:8],"ts":time.time(),"q":q[:200],"loops":loops,"citations":len(fin["citations"])}); _save(s)
    _audit("run",{"loops":loops,"citations":len(fin["citations"])},detail=q[:120])
    return out

def check_view():
    s=_load(); return (f"GEMINI RESEARCH GRAPH LAYER v{VERSION} — {SOURCE} ({LICENSE}) | "
                        f"runs={len(s.get('runs',[]))} | llm={'on' if _LLM else 'offline'} search={'hook' if _SEARCH else 'stub'}")
def history_view(n=10):
    s=_load(); rows=(s.get("runs") or [])[-n:]
    if not rows: return "GRESEARCH history khali hai."
    lines=["GRESEARCH history:"];
    for r in reversed(rows): lines.append(f"  {r['id']} loops={r['loops']} cites={r['citations']} :: {r['q'][:70]}")
    return "\n".join(lines)
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "GRESEARCH audit khali hai."
    return "GRESEARCH audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)

def handle_gresearch_command(text:str, raw:str=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("gresearch","geminiresearch"): return None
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
    if sub=="run":
        bits=rest.rsplit(maxsplit=1); loops=2; q=rest
        if len(bits)==2 and bits[1].isdigit(): loops=int(bits[1]); q=bits[0]
        r=run_research(q, max_loops=loops)
        if not r.get("ok"): return f"❌ {r.get('error')}"
        lines=[f"GRESEARCH RUN — loops={r['loops']} citations={len(r['citations'])}", r["answer"]]
        if r["citations"]: lines.append("Citations: " + "; ".join(c.get("url","") for c in r["citations"][:5]))
        return "\n".join(lines)
    return f"❌ {_USAGE}"

def tool_gresearch(op="check", text="", loops=2, limit=10):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="run":
            r=run_research(text, max_loops=int(loops or 2)); return json.dumps({"ok":r.get("ok"),"answer":r.get("answer"),"citations":r.get("citations"),"loops":r.get("loops")}, ensure_ascii=False) if r.get("ok") else f"❌ {r.get('error')}"
        if op=="history": return history_view(int(limit or 10))
        if op=="audit": return audit_view(int(limit or 20))
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ gresearch error: {e}"

__all__=["VERSION","SOURCE","LICENSE","set_llm","set_search","generate_queries","web_research","reflect","finalize","run_research","check_view","handle_gresearch_command","tool_gresearch"]
