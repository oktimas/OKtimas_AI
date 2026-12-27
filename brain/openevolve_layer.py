"""OpenEvolve Layer v1.0 — brain/openevolve_layer.py

Feature adopted: algorithmicsuperintelligence/openevolve (**Apache-2.0**)
— house-impl, upstream code copied nahi. "Open-source implementation of
AlphaEvolve" (evolutionary coding agent: LLM mutates programs, evaluator
scores, MAP-Elites + island populations).

OKTIMAS native port (offline/stdlib-only, no LLM required):
  * Program DB with islands (separate populations) + elite map (MAP-Elites-lite
    by score bucket x code-length bucket) — diversity + quality.
  * Mutate/evolve loop: heuristic mutations + optional LLM hook.
  * Evaluator: sandbox_layer reuse (safe local exec) or custom scorer hook.
  * Diff-style child record (parent->child), metrics, history + audit.
  * Compatible upgrade for science_batch.openevolve stub.

Commands (`openevolve ...`):
    openevolve check
    openevolve seed <name> :: <code>
    openevolve run <name> [steps] [islands]
    openevolve best <name>
    openevolve show <name>
    openevolve history [n] | openevolve audit [n]
"""
from __future__ import annotations
import json, os, random, re, time, uuid
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/algorithmicsuperintelligence/openevolve"
LICENSE = "Apache-2.0"
_DATA = Path(__file__).resolve().parent / "data"
_STATE = _DATA / "openevolve_state.json"
_AUDIT = _DATA / "openevolve_audit.jsonl"
MAX_POP = 40; MAX_STEPS = 20; MAX_RUNS = 300; MAX_CODE = 20_000
_USAGE = ("openevolve: check | seed <name> :: <code> | run <name> [steps] [islands] | "
          "best <name> | show <name> | history [n] | audit [n]")

_LLM: Optional[Callable[[str, str], str]] = None
_SCORER: Optional[Callable[[str], float]] = None
def set_llm(fn): global _LLM; _LLM = fn
def set_scorer(fn): global _SCORER; _SCORER = fn
def state_path() -> Path: return Path(os.environ.get("OKTIMAS_OPENEVOLVE_STATE") or _STATE)
def audit_path() -> Path: return Path(os.environ.get("OKTIMAS_OPENEVOLVE_AUDIT") or _AUDIT)

def _audit(op, args, detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), "hassan").record("openevolve", {"op": op, **args},
            decision="allow", status="ok", risk="low", detail=detail, mode="offline")
    except Exception: pass

def _load():
    p = state_path()
    if p.exists():
        try:
            d=json.loads(p.read_text(encoding="utf-8"))
            if isinstance(d, dict) and "db" in d: d.setdefault("runs",[]); return d
        except Exception: pass
    return {"db": {}, "runs": []}

def _save(s):
    s["runs"] = (s.get("runs") or [])[-MAX_RUNS:]
    p=state_path(); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")

def _slug(name):
    n=re.sub(r"[^a-zA-Z0-9_.:-]+","-",(name or "").strip()).strip("-")
    return n[:120] or "prog"
def _clip(v,n=MAX_CODE): s=str(v or ""); return s if len(s)<=n else s[:n]+"…"

def _eval_code(code: str) -> Dict[str, Any]:
    code=_clip(code).strip()
    if not code: return {"ok":False,"score":-1.0,"out":"empty","ran":False}
    if _SCORER is not None:
        try: return {"ok":True,"score":round(float(_SCORER(code)),4),"out":"scored","ran":True}
        except Exception: pass
    try:
        from brain.sandbox_layer import run_code as _run, check_code as _cc
        ok, reason = _cc(code); out=_run(code, timeout=5)
        blocked = str(out).startswith("⛔") or str(out).startswith("❌")
        ran = ok and not blocked and "Traceback" not in str(out)
    except Exception as e:
        ran, out, ok, reason = False, str(e), True, ""
    score=0.0
    if ran: score += 3.0
    if "def " in code: score += 1.5
    if "return " in code: score += 1.0
    if re.search(r"\bfor\b|\bwhile\b", code): score += 0.4
    if re.search(r"\bif\b", code): score += 0.3
    if "import " in code: score += 0.1
    score += min(0.5, len(code)/4000)
    if "Traceback" in str(out): score -= 1.0
    if not ok: score -= 2.0
    return {"ok":True,"score":round(score,4),"out":_clip(out,500),"ran":ran,"reason":reason}

def _feature_key(code:str, score:float) -> str:
    # MAP-Elites-lite bins: score bucket + size bucket (diversity)
    sb = int(max(0, min(9, score)))  # 0..9
    lb = min(4, len(code)//400)      # 0..4
    return f"s{sb}-l{lb}"

def _mutate(code:str, rng:random.Random, feedback:str="") -> str:
    if _LLM is not None:
        try:
            prompt = ("Mutate/improve this program. Keep it valid Python.\n"
                      f"Feedback: {feedback[:300]}\nCODE:\n{code}")
            out=_LLM("mutate", prompt)
            if out and out.strip() and out.strip()!=code.strip():
                return _clip(out.strip(), MAX_CODE)
        except Exception: pass
    s=code
    if "def " in s and "return" not in s: s += "\n    return None"
    choices=[
        lambda x: x + f"\n# evo-mutation-{rng.randint(1,999)}",
        lambda x: re.sub(r"return\s+([^\n]+)", r"return (\1)", x, count=1),
        lambda x: x.replace(">=", ">",1) if ">=" in x else x.replace("<=", "<",1),
        lambda x: x.replace(" + 0", " + 1",1) if " + 0" in x else x.replace(" - 0", " + 0",1),
        lambda x: ("def solve(x):\n    \"\"\"evolved\"\"\"\n    return x\n" if "def " not in x else x),
    ]
    out = rng.choice(choices)(s)
    if out.strip()==s.strip(): out = s + "\npass"
    return _clip(out, MAX_CODE)

def _mk(code:str, parent:Optional[str]=None):
    ev=_eval_code(code)
    return {"id":uuid.uuid4().hex[:8],"parent":parent,"code":_clip(code),
            "score":ev["score"],"ran":ev.get("ran",False),"out":ev.get("out",""),
            "key":_feature_key(code, ev["score"])}

def seed(name:str, code:str, islands:int=2):
    name=_slug(name); code=_clip(code).strip()
    if not code: return {"ok":False,"error":"code required"}
    islands=max(1,min(int(islands or 2),5))
    base=_mk(code)
    pops={f"island_{i}":[dict(base)] for i in range(islands)}
    elites={base["key"]: dict(base)}
    s=_load(); s["db"][name]={"name":name,"islands":islands,"pops":pops,"elites":elites,"updated":time.time()}
    _save(s); _audit("seed",{"name":name,"islands":islands})
    return {"ok":True,"name":name,"score":base["score"],"islands":islands}

def run_evolve(name:str, steps:int=3, islands:Optional[int]=None, seed_n:int=42):
    name=_slug(name)
    try: steps=max(1,min(int(steps),MAX_STEPS))
    except Exception: steps=3
    s=_load(); rec=s["db"].get(name)
    if not rec: return {"ok":False,"error":f"not found: {name} (pehle seed karo)"}
    rng=random.Random(seed_n)
    pops=rec.get("pops") or {"island_0":[]}
    elites=rec.get("elites") or {}
    # optionally change island count
    if islands:
        islands=max(1,min(int(islands),5))
        # ensure islands exist
        for i in range(islands): pops.setdefault(f"island_{i}", list(next(iter(pops.values()))[:1]))
        # trim extras
        for k in list(pops.keys()):
            if int(k.split("_")[-1]) >= islands: pops.pop(k,None)
        rec["islands"]=islands
    before=max((p["score"] for isl in pops.values() for p in isl), default=0.0)
    for _ in range(steps):
        for isl_name, pop in list(pops.items()):
            if not pop: continue
            # parent: elite or best of island
            parent = max(pop, key=lambda x: (float(x["score"]), -len(x.get("code",""))))
            child=_mk(_mutate(parent["code"], rng, feedback=parent.get("out","")), parent=parent["id"])
            pop.append(child)
            # MAP-Elites update
            k=child["key"]
            if k not in elites or float(child["score"]) >= float(elites[k]["score"]):
                elites[k]=dict(child)
            # keep island bounded (quality+diversity: best per key then top)
            by={}
            for p in pop:
                kk=p["key"]
                if kk not in by or float(p["score"])>float(by[kk]["score"]): by[kk]=p
            pop2=list(by.values())
            pop2.sort(key=lambda x:(-float(x["score"]), x["id"]))
            pops[isl_name]=pop2[:max(5, MAX_POP//max(1,len(pops)))]
        # migration: copy global best to each island occasionally
        if elites:
            gbest=max(elites.values(), key=lambda x: float(x["score"]))
            for isl_name in pops:
                if not any(p["id"]==gbest["id"] for p in pops[isl_name]):
                    pops[isl_name].append(dict(gbest))
    after=max((p["score"] for isl in pops.values() for p in isl), default=before)
    rec["pops"]=pops; rec["elites"]=elites; rec["updated"]=time.time(); s["db"][name]=rec
    run={"id":uuid.uuid4().hex[:8],"ts":time.time(),"name":name,"steps":steps,
         "before":before,"after":after,"islands":len(pops),"elites":len(elites)}
    s.setdefault("runs",[]).append(run); _save(s)
    _audit("run",{"name":name,"steps":steps,"before":before,"after":after})
    best=max(elites.values(), key=lambda x: float(x["score"])) if elites else None
    return {"ok":True, **run, "best":best}

def best_of(name:str):
    name=_slug(name); s=_load(); rec=s["db"].get(name)
    if not rec: return {"ok":False,"error":f"not found: {name}"}
    elites=rec.get("elites") or {}
    if not elites: return {"ok":False,"error":"empty"}
    b=max(elites.values(), key=lambda x: float(x["score"]))
    return {"ok":True,"name":name,"best":b,"elites":len(elites)}

def show(name:str):
    name=_slug(name); s=_load(); rec=s["db"].get(name)
    if not rec: return {"ok":False,"error":f"not found: {name}"}
    return {"ok":True,"name":name,"islands":rec.get("islands"),"pops":rec.get("pops"),"elites":rec.get("elites")}

def check_view():
    s=_load()
    return (f"OPENEVOLVE LAYER v{VERSION} — {SOURCE} ({LICENSE}) | "
            f"programs={len(s.get('db',{}))} runs={len(s.get('runs',[]))} | "
            f"map=MAP-Elites-lite islands=yes eval=sandbox_layer(reuse) "
            f"llm={'on' if _LLM else 'offline'} scorer={'hook' if _SCORER else 'heuristic'}")

def history_view(n=10):
    s=_load(); rows=(s.get("runs") or [])[-n:]
    if not rows: return "OPENEVOLVE history khali hai."
    lines=["OPENEVOLVE history (latest first):"]
    for r in reversed(rows):
        ts=time.strftime("%Y-%m-%d %H:%M", time.localtime(r["ts"]))
        lines.append(f"  {r['id']} {ts} {r['name']} isl={r.get('islands')} {r['before']:.3f}->{r['after']:.3f}")
    return "\n".join(lines)

def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog
        rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "OPENEVOLVE audit khali hai."
    return "OPENEVOLVE audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)

def handle_openevolve_command(text:str, raw:str=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower()!="openevolve": return None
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
    if sub=="seed":
        if "::" not in rest: return "❌ openevolve seed <name> :: <code>"
        name,code=rest.split("::",1); r=seed(name.strip(), code.strip())
        return (f"OPENEVOLVE SEED — {r['name']} score={r['score']:.3f} islands={r['islands']}" if r.get("ok") else f"❌ {r.get('error')}")
    if sub=="run":
        bits=rest.split();
        if not bits: return "❌ openevolve run <name> [steps] [islands]"
        name=bits[0]; steps=int(bits[1]) if len(bits)>1 and bits[1].isdigit() else 3
        islands=int(bits[2]) if len(bits)>2 and bits[2].isdigit() else None
        r=run_evolve(name,steps=steps,islands=islands)
        if not r.get("ok"): return f"❌ {r.get('error')}"
        b=r.get("best") or {}
        return (f"OPENEVOLVE RUN — {r['name']} {r['before']:.3f}->{r['after']:.3f} islands={r['islands']} elites={r['elites']}\n"
                f"BEST [{b.get('score',0):.3f}] key={b.get('key')} ran={b.get('ran')}\n{b.get('code','')[:300]}")
    if sub=="best":
        r=best_of(rest.strip());
        if not r.get("ok"): return f"❌ {r.get('error')}"
        b=r["best"]; return f"OPENEVOLVE BEST — {r['name']} [{b['score']:.3f}] key={b['key']}\n{b['code']}"
    if sub=="show":
        r=show(rest.strip());
        if not r.get("ok"): return f"❌ {r.get('error')}"
        return f"OPENEVOLVE SHOW — {r['name']} islands={r['islands']} elites={len(r.get('elites') or {})}"
    return f"❌ {_USAGE}"

def tool_openevolve(op="check", name="", code="", text="", steps=3, islands=2, limit=10):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="history": return history_view(int(limit or 10))
        if op=="audit": return audit_view(int(limit or 20))
        if op=="seed":
            r=seed(name or "prog", code or text, islands=int(islands or 2))
            return f"OPENEVOLVE SEED {r['name']} {r['score']:.3f}" if r.get("ok") else f"❌ {r.get('error')}"
        if op=="run":
            r=run_evolve(name, steps=int(steps or 3), islands=int(islands) if islands else None)
            if not r.get("ok"): return f"❌ {r.get('error')}"
            b=r.get("best") or {}; return f"OPENEVOLVE RUN {r['before']:.3f}->{r['after']:.3f} best=[{b.get('score',0):.3f}]"
        if op=="best":
            r=best_of(name); return (f"[{r['best']['score']:.3f}]\n{r['best']['code']}" if r.get("ok") else f"❌ {r.get('error')}")
        if op=="show":
            r=show(name); return json.dumps({"name":r.get("name"),"islands":r.get("islands"),"elites":len((r.get("elites") or {}))}) if r.get("ok") else f"❌ {r.get('error')}"
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ openevolve error: {e}"

__all__=["VERSION","SOURCE","LICENSE","set_llm","set_scorer","seed","run_evolve","best_of","show","check_view","history_view","audit_view","handle_openevolve_command","tool_openevolve"]
