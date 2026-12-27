"""FunSearch Layer v1.0 — brain/funsearch_layer.py

Feature adopted: google-deepmind/funsearch (**Apache-2.0**) — house-impl,
upstream code copied nahi. Paper: "Mathematical discoveries from program
search with large language models" (Romera-Paredes et al., Nature 2023).

FunSearch idea: LLM se functions/programs evolve karo, evaluator se
score karo, best programs ko population mein rakho (island/evolutionary
search). "Pairing a pre-trained LLM with a systematic evaluator."

OKTIMAS native port (offline/stdlib-only):
  * program population (islands-lite) with score + signature
  * mutate operators (heuristic) + optional LLM hook
  * evaluator: sandbox_layer.run_code REUSE (safe local exec) ya custom scorer hook
  * best-program tracking + history + audit

Commands (`funsearch ...`):
    funsearch check
    funsearch seed <name> :: <python_function_code>
    funsearch run <name> [steps]      # mutate+eval loop
    funsearch best <name>
    funsearch show <name>
    funsearch history [n] | funsearch audit [n]
"""
from __future__ import annotations
import json, os, random, re, time, uuid
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/google-deepmind/funsearch"
LICENSE = "Apache-2.0"
_DATA = Path(__file__).resolve().parent / "data"
_STATE = _DATA / "funsearch_state.json"
_AUDIT = _DATA / "funsearch_audit.jsonl"
MAX_POP = 30; MAX_STEPS = 15; MAX_RUNS = 300; MAX_CODE = 20_000
_USAGE = ("funsearch: check | seed <name> :: <code> | run <name> [steps] | "
          "best <name> | show <name> | history [n] | audit [n]")

_LLM: Optional[Callable[[str], str]] = None
_SCORER: Optional[Callable[[str], float]] = None

def set_llm(fn): global _LLM; _LLM = fn
def set_scorer(fn): global _SCORER; _SCORER = fn
def state_path() -> Path: return Path(os.environ.get("OKTIMAS_FUNSEARCH_STATE") or _STATE)
def audit_path() -> Path: return Path(os.environ.get("OKTIMAS_FUNSEARCH_AUDIT") or _AUDIT)

def _audit(op, args, detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), "hassan").record("funsearch", {"op": op, **args},
            decision="allow", status="ok", risk="low", detail=detail, mode="offline")
    except Exception: pass

def _load():
    p = state_path()
    if p.exists():
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(d, dict) and "pops" in d: d.setdefault("runs", []); return d
        except Exception: pass
    return {"pops": {}, "runs": []}

def _save(s):
    s["runs"] = (s.get("runs") or [])[-MAX_RUNS:]
    p = state_path(); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")

def _slug(name):
    n = re.sub(r"[^a-zA-Z0-9_.:-]+", "-", (name or "").strip()).strip("-")
    return n[:120] or "prog"

def _clip(v, n=MAX_CODE): s = str(v or ""); return s if len(s) <= n else s[:n] + "…"

def _eval_code(code: str) -> Dict[str, Any]:
    """Evaluate program: sandbox exec (reuse) + heuristic quality score."""
    code = _clip(code).strip()
    if not code: return {"ok": False, "score": -1.0, "out": "empty"}
    if _SCORER is not None:
        try:
            sc = float(_SCORER(code))
            return {"ok": True, "score": round(sc, 4), "out": "scored"}
        except Exception: pass
    # static/sandbox check via existing sandbox_layer (reuse, no duplicate)
    try:
        from brain.sandbox_layer import run_code as _run, check_code as _cc
        ok, reason = _cc(code)
        out = _run(code, timeout=5)
        blocked = str(out).startswith("⛔") or str(out).startswith("❌")
        ran = ok and not blocked and "Traceback" not in str(out)
    except Exception as e:
        ran, out, ok, reason = False, str(e), True, ""
    # heuristic score: runs + structure signals
    score = 0.0
    if ran: score += 3.0
    if "def " in code: score += 1.5
    if "return" in code: score += 1.0
    if re.search(r"for |while ", code): score += 0.5
    if re.search(r"if ", code): score += 0.3
    if len(code) > 30: score += 0.2
    # penalty for obvious badness
    if "Traceback" in str(out): score -= 1.0
    if not ok: score -= 2.0
    return {"ok": True, "score": round(score, 4), "out": _clip(out, 500), "ran": ran}

def _mutate(code: str, rng: random.Random) -> str:
    if _LLM is not None:
        try:
            out = _LLM("Improve this python function for correctness and score:\n" + code)
            if out and out.strip() and out.strip() != code.strip():
                return _clip(out.strip(), MAX_CODE)
        except Exception:
            pass
    s = code
    if "def " in s and "return" not in s:
        s = s + "\n    return None"
    ops = [
        lambda x: (x + "\n# tuned"),
        lambda x: re.sub(r"return\s+([^\n]+)", r"return (\1)", x, count=1),
        lambda x: (x + "\n") if not x.endswith("\n") else x,
        lambda x: x.replace(" + 1", " + 2", 1) if " + 1" in x else x.replace(" - 1", " + 0", 1),
        lambda x: ("def solve(x):\n    return x\n" if "def " not in x else x),
    ]
    out = rng.choice(ops)(s)
    if out.strip() == s.strip():
        out = s + "\n# evo"
    return _clip(out, MAX_CODE)

def _mk(code, rng_name=""):
    ev = _eval_code(code)
    return {"id": uuid.uuid4().hex[:8], "code": _clip(code, MAX_CODE),
            "score": ev.get("score", 0.0), "out": ev.get("out", ""), "ran": ev.get("ran", False)}

def seed(name: str, code: str):
    name = _slug(name); code = _clip(code).strip()
    if not code: return {"ok": False, "error": "code required"}
    s = _load(); pop = [_mk(code)]
    s["pops"][name] = {"name": name, "pop": pop, "updated": time.time()}
    _save(s); _audit("seed", {"name": name})
    return {"ok": True, "name": name, "score": pop[0]["score"]}

def run_search(name: str, steps: int = 3, seed_n: int = 42):
    name = _slug(name)
    try: steps = max(1, min(int(steps), MAX_STEPS))
    except Exception: steps = 3
    s = _load(); rec = s["pops"].get(name)
    if not rec: return {"ok": False, "error": f"not found: {name} (pehle seed karo)"}
    pop = list(rec.get("pop") or [])
    rng = random.Random(seed_n)
    before = max((p["score"] for p in pop), default=0.0)
    for _ in range(steps):
        parent = max(pop, key=lambda x: x["score"]) if pop else {"code": "def solve(x):\n    return x"}
        child_code = _mutate(parent["code"], rng)
        child = _mk(child_code)
        pop.append(child)
        pop.sort(key=lambda x: (-float(x["score"]), x["id"]))
        pop = pop[:MAX_POP]
    after = max((p["score"] for p in pop), default=0.0)
    rec["pop"] = pop; rec["updated"] = time.time(); s["pops"][name] = rec
    run = {"id": uuid.uuid4().hex[:8], "ts": time.time(), "name": name,
           "steps": steps, "before": before, "after": after}
    s.setdefault("runs", []).append(run); _save(s)
    _audit("run", {"name": name, "steps": steps, "before": before, "after": after})
    return {"ok": True, **run, "best": pop[0] if pop else None}

def best_of(name: str):
    name = _slug(name); s = _load(); rec = s["pops"].get(name)
    if not rec: return {"ok": False, "error": f"not found: {name}"}
    pop = rec.get("pop") or []
    if not pop: return {"ok": False, "error": "empty"}
    return {"ok": True, "name": name, "best": max(pop, key=lambda x: float(x["score"]))}

def show(name: str):
    name = _slug(name); s = _load(); rec = s["pops"].get(name)
    if not rec: return {"ok": False, "error": f"not found: {name}"}
    return {"ok": True, "name": name, "pop": rec.get("pop") or []}

def check_view():
    s = _load()
    return (f"FUNSEARCH LAYER v{VERSION} — {SOURCE} ({LICENSE}) | "
            f"pops={len(s.get('pops',{}))} runs={len(s.get('runs',[]))} | "
            f"eval=sandbox_layer(reuse) scorer={'hook' if _SCORER else 'heuristic'} llm={'on' if _LLM else 'offline'}")

def history_view(n=10):
    s=_load(); rows=(s.get("runs") or [])[-n:]
    if not rows: return "FUNSEARCH history khali hai."
    lines=["FUNSEARCH history (latest first):"]
    for r in reversed(rows):
        ts=time.strftime("%Y-%m-%d %H:%M", time.localtime(r["ts"]))
        lines.append(f"  {r['id']} {ts} {r['name']} {r['before']:.3f}->{r['after']:.3f}")
    return "\n".join(lines)

def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog
        rows = AuditLog(audit_path(), "hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "FUNSEARCH audit khali hai."
    return "FUNSEARCH audit:\n" + "\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)

def handle_funsearch_command(text: str, raw: str = ""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("funsearch","fs"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="history":
        try: n=int(rest.split()[0])
        except Exception: n=10
        return history_view(n)
    if sub=="audit":
        try: n=int(rest.split()[0])
        except Exception: n=20
        return audit_view(n)
    if sub=="seed":
        if "::" not in rest: return "❌ funsearch seed <name> :: <python code>"
        name, code = rest.split("::",1); r=seed(name.strip(), code.strip())
        return f"FUNSEARCH SEED — {r['name']} score={r['score']:.3f}" if r.get("ok") else f"❌ {r.get('error')}"
    if sub=="run":
        bits=rest.split();
        if not bits: return "❌ funsearch run <name> [steps]"
        name=bits[0]; steps=int(bits[1]) if len(bits)>1 and bits[1].isdigit() else 3
        r=run_search(name, steps=steps)
        if not r.get("ok"): return f"❌ {r.get('error')}"
        b=r.get("best") or {}
        return f"FUNSEARCH RUN — {r['name']} {r['before']:.3f}->{r['after']:.3f}\nBEST [{b.get('score',0):.3f}] ran={b.get('ran')}\n{b.get('code','')[:300]}"
    if sub=="best":
        r=best_of(rest.strip());
        if not r.get("ok"): return f"❌ {r.get('error')}"
        b=r["best"]; return f"FUNSEARCH BEST — {r['name']} [{b['score']:.3f}] ran={b.get('ran')}\n{b['code']}"
    if sub=="show":
        r=show(rest.strip());
        if not r.get("ok"): return f"❌ {r.get('error')}"
        lines=[f"FUNSEARCH SHOW — {r['name']} ({len(r['pop'])})"]
        for p in r["pop"][:10]: lines.append(f"  [{p['score']:.3f}] ran={p.get('ran')} {p['code'][:90]}")
        return "\n".join(lines)
    return f"❌ {_USAGE}"

def tool_funsearch(op="check", name="", code="", text="", steps=3, limit=10):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="history": return history_view(int(limit or 10))
        if op=="audit": return audit_view(int(limit or 20))
        if op=="seed":
            r=seed(name or "prog", code or text); return (f"FUNSEARCH SEED {r['name']} {r['score']:.3f}" if r.get("ok") else f"❌ {r.get('error')}")
        if op=="run":
            r=run_search(name, steps=int(steps or 3))
            if not r.get("ok"): return f"❌ {r.get('error')}"
            b=r.get("best") or {}; return f"FUNSEARCH RUN {r['before']:.3f}->{r['after']:.3f} best=[{b.get('score',0):.3f}]"
        if op=="best":
            r=best_of(name); return (f"[{r['best']['score']:.3f}]\n{r['best']['code']}" if r.get("ok") else f"❌ {r.get('error')}")
        if op=="show":
            r=show(name); return (json.dumps([{"score":p["score"],"ran":p.get("ran")} for p in r["pop"][:10]]) if r.get("ok") else f"❌ {r.get('error')}")
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ funsearch error: {e}"

__all__=["VERSION","SOURCE","LICENSE","set_llm","set_scorer","seed","run_search","best_of","show","check_view","history_view","audit_view","handle_funsearch_command","tool_funsearch"]