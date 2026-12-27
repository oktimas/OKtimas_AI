"""MemMachine pattern layer v1.0
Source inspiration: MemMachine/MemMachine (Apache-2.0). No upstream code copied.
Native OKTIMAS memory-layer pattern: episodic + profile/semantic + working memory,
add/search/list/forget/context/export. Offline stdlib-only.

Commands: mmem check|add <episodic|profile|working> :: <text>|search <query>|list [type]|forget <id>|context <query>|export <path>|history [n]|audit [n]
"""
from __future__ import annotations
import json, os, time, uuid, re
from pathlib import Path
from typing import Any, Dict, List

VERSION="1.0.0-oktimas-port"
SOURCE="https://github.com/MemMachine/MemMachine"
LICENSE="Apache-2.0"
_DATA=Path(__file__).resolve().parent/"data"
_STATE=_DATA/"memmachine_state.json"
_AUDIT=_DATA/"memmachine_audit.jsonl"
_USAGE=("mmem: check | add <episodic|profile|working> :: <text> | search <query> | list [type] | "
        "forget <id> | context <query> | export <path> | history [n] | audit [n]")
_TYPES={"episodic","profile","working"}

def state_path(): return Path(os.environ.get("OKTIMAS_MMEM_STATE") or _STATE)
def audit_path(): return Path(os.environ.get("OKTIMAS_MMEM_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("mmem",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def _load():
    p=state_path()
    if p.exists():
        try:
            d=json.loads(p.read_text(encoding="utf-8"))
            if isinstance(d,dict):
                d.setdefault("items",[]); d.setdefault("runs",[]); return d
        except Exception: pass
    return {"items":[],"runs":[]}
def _save(s):
    s["items"]=(s.get("items") or [])[-2000:]
    s["runs"]=(s.get("runs") or [])[-300:]
    p=state_path(); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(s,indent=2,ensure_ascii=False),encoding="utf-8")
def _clip(v,n=2000): s=str(v or ""); return s if len(s)<=n else s[:n]+"…"
def _now(): return time.time()

def add_memory(kind:str, text:str, tags:List[str]=None, meta:Dict[str,Any]=None)->Dict[str,Any]:
    kind=(kind or "episodic").lower().strip()
    if kind not in _TYPES: return {"ok":False,"error":f"unknown type: {kind}. use episodic|profile|working"}
    text=_clip(text,4000).strip()
    if not text: return {"ok":False,"error":"text required"}
    s=_load(); item={"id":uuid.uuid4().hex[:10],"type":kind,"text":text,"tags":tags or [],"meta":meta or {},"ts":_now()}
    s.setdefault("items",[]).append(item)
    s.setdefault("runs",[]).append({"op":"add","id":item["id"],"type":kind,"ts":item["ts"]})
    _save(s); _audit("add",{"id":item["id"],"type":kind})
    return {"ok":True,"item":item}

def search_memory(query:str, kind:str="", limit:int=10)->Dict[str,Any]:
    q=(query or "").lower().strip(); terms=[t for t in re.split(r"\W+", q) if t]
    s=_load(); out=[]
    for it in reversed(s.get("items") or []):
        if kind and it.get("type")!=kind: continue
        hay=(str(it.get("text",""))+" "+" ".join(it.get("tags") or [])).lower()
        score=sum(1 for t in terms if t in hay) if terms else 1
        if score>0: out.append({"score":score, **it})
    out.sort(key=lambda x:(-x["score"], -float(x.get("ts",0))))
    return {"ok":True,"query":query,"count":len(out[:limit]),"items":out[:limit]}

def list_memory(kind:str="", limit:int=20)->Dict[str,Any]:
    s=_load(); items=[i for i in s.get("items",[]) if (not kind or i.get("type")==kind)]
    items=list(reversed(items))[:max(1,int(limit or 20))]
    return {"ok":True,"count":len(items),"items":items}

def forget_memory(item_id:str)->Dict[str,Any]:
    s=_load(); before=len(s.get("items",[]))
    s["items"]=[i for i in s.get("items",[]) if i.get("id")!=item_id]
    removed=before-len(s["items"]); _save(s); _audit("forget",{"id":item_id,"removed":removed})
    return {"ok":removed>0,"id":item_id,"removed":removed}

def build_context(query:str, limit:int=8)->Dict[str,Any]:
    # MemMachine-style context: relevant episodic + profile facts + recent working
    s=_load(); qres=search_memory(query, limit=limit)
    profile=[i for i in reversed(s.get("items",[])) if i.get("type")=="profile"][:3]
    working=[i for i in reversed(s.get("items",[])) if i.get("type")=="working"][:3]
    seen=set(); ctx=[]
    for src in (qres.get("items",[]), profile, working):
        for it in src:
            iid=it.get("id")
            if iid in seen: continue
            seen.add(iid); ctx.append({"id":iid,"type":it.get("type"),"text":it.get("text")})
    return {"ok":True,"query":query,"context":ctx[:limit], "profile_count":len(profile), "working_count":len(working)}

def export_memory(path:str)->Dict[str,Any]:
    s=_load(); out=Path(path); out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps({"version":VERSION,"source":SOURCE,"items":s.get("items",[])}, indent=2, ensure_ascii=False), encoding="utf-8")
    _audit("export",{"path":_clip(str(out),120),"count":len(s.get("items",[]))})
    return {"ok":True,"path":str(out),"count":len(s.get("items",[]))}

def check_view():
    s=_load(); items=s.get("items",[])
    by={t:sum(1 for i in items if i.get("type")==t) for t in sorted(_TYPES)}
    return f"MEMMACHINE LAYER v{VERSION} — {SOURCE} ({LICENSE}) | items={len(items)} by_type={by} | types=episodic,profile,working"
def history_view(n=10):
    s=_load(); rows=(s.get("runs") or [])[-n:]
    if not rows: return "MMem history khali hai."
    return "MMem history:\n"+"\n".join(f"  {r.get('op')} {r.get('type','')} {r.get('id','')}" for r in reversed(rows))
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "MMem audit khali hai."
    return "MMem audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)

def handle_mmem_command(text:str, raw:str=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("mmem","memmachine"): return None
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
    if sub=="add":
        if "::" not in rest: return "❌ mmem add <episodic|profile|working> :: <text>"
        kind,body=rest.split("::",1); kind=kind.strip().lower() or "episodic"
        r=add_memory(kind, body.strip())
        return f"MMEM ADD id={r['item']['id']} type={kind}" if r.get("ok") else f"❌ {r.get('error')}"
    if sub=="search":
        if not rest.strip(): return "❌ mmem search <query>"
        r=search_memory(rest.strip()); 
        if not r["items"]: return f"MMEM SEARCH '{rest.strip()}' -> 0 results"
        lines=[f"MMEM SEARCH '{rest.strip()}' -> {r['count']} results:"]
        for it in r["items"]: lines.append(f"  [{it['type']}] {it['id']} score={it['score']} :: {_clip(it['text'],120)}")
        return "\n".join(lines)
    if sub=="list":
        kind=rest.strip().lower(); r=list_memory(kind)
        if not r["items"]: return f"MMEM LIST ({kind or 'all'}) khali."
        lines=[f"MMEM LIST ({kind or 'all'}) count={r['count']}:"]
        for it in r["items"]: lines.append(f"  [{it['type']}] {it['id']} :: {_clip(it['text'],120)}")
        return "\n".join(lines)
    if sub=="forget":
        rid=rest.strip(); 
        if not rid: return "❌ mmem forget <id>"
        r=forget_memory(rid); return f"MMEM FORGET {rid} removed={r['removed']}" if r.get("ok") else f"❌ not found: {rid}"
    if sub=="context":
        if not rest.strip(): return "❌ mmem context <query>"
        r=build_context(rest.strip())
        lines=[f"MMEM CONTEXT '{rest.strip()}' items={len(r['context'])} (profile={r['profile_count']} working={r['working_count']}):"]
        for it in r["context"]: lines.append(f"  [{it['type']}] {_clip(it['text'],140)}")
        return "\n".join(lines)
    if sub=="export":
        if not rest.strip(): return "❌ mmem export <path>"
        r=export_memory(rest.strip()); return f"MMEM EXPORT count={r['count']} path={r['path']}"
    return f"❌ {_USAGE}"

def tool_mmem(op="check", type="episodic", text="", query="", id="", path="", limit=10):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="add": return json.dumps(add_memory(type, text), ensure_ascii=False)
        if op=="search": return json.dumps(search_memory(query or text, kind=type if type!="episodic" else "", limit=int(limit or 10)), ensure_ascii=False)
        if op=="list": return json.dumps(list_memory(type if type in _TYPES else "", int(limit or 20)), ensure_ascii=False)
        if op=="forget": return json.dumps(forget_memory(id), ensure_ascii=False)
        if op=="context": return json.dumps(build_context(query or text, int(limit or 8)), ensure_ascii=False)
        if op=="export": return json.dumps(export_memory(path or str(_DATA/"memmachine_export.json")), ensure_ascii=False)
        if op=="history": return history_view(int(limit or 10))
        if op=="audit": return audit_view(int(limit or 20))
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ mmem error: {e}"

__all__=["VERSION","SOURCE","LICENSE","add_memory","search_memory","list_memory","forget_memory","build_context","export_memory","check_view","handle_mmem_command","tool_mmem"]
