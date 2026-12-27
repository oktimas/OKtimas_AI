"""OPRO Layer v1.0 — brain/opro_layer.py

Feature adopted: google-deepmind/opro (**Apache-2.0**) — house-impl,
upstream code copied nahi. Paper: "Large Language Models as Optimizers"
(Yang et al., 2023).

OPRO idea: LLM ko optimizer ki tarah use karo — meta-prompt mein pehle
solutions + unke scores (trajectory) do, LLM se naye/better solutions
propose karwao, evaluate karo, repeat. "The optimization task is
described in natural language."

Upstream (PaLM/GPT API + dataset eval) ki jagah **stdlib-only house
port** — offline deterministic proposer + optional LLM hook:

  * trajectory: [(solution, score)] sorted best-first in meta prompt
  * meta-prompt builder (OPRO paper shape: task + scored examples + "generate new")
  * proposer: heuristic/offline (mutate top solutions) OR set_llm hook
  * scorer: reuse lmops heuristic / set_scorer hook
  * supports prompt optimization AND generic text optimization (objective text)

Commands (`opro ...`):
    opro check
    opro seed <name> :: objective || s1 || s2
    opro run <name> [steps]
    opro best <name>
    opro meta <name>         # show meta-prompt
    opro history [n] | opro audit [n]
"""
from __future__ import annotations

import json
import os
import random
import re
import time
import uuid
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/google-deepmind/opro"
LICENSE = "Apache-2.0"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "opro_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "opro_audit.jsonl"
MAX_TEXT = 20_000
MAX_TRAJ = 30
MAX_STEPS = 15
MAX_RUNS = 300
_USAGE = ("opro: check | seed <name> :: objective || s1 || s2 | run <name> [steps] | "
          "best <name> | meta <name> | history [n] | audit [n]")

_LLM: Optional[Callable[[str], str]] = None
_SCORER: Optional[Callable[[str, str], float]] = None


def set_llm(fn: Optional[Callable[[str], str]]) -> None:
    global _LLM; _LLM = fn

def set_scorer(fn: Optional[Callable[[str, str], float]]) -> None:
    global _SCORER; _SCORER = fn

def state_path() -> Path:
    return Path(os.environ.get("OKTIMAS_OPRO_STATE") or _STATE_DEFAULT)

def audit_path() -> Path:
    return Path(os.environ.get("OKTIMAS_OPRO_AUDIT") or _AUDIT_DEFAULT)

def _audit(op: str, args: Dict[str, Any], detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), "hassan").record(
            "opro", {"op": op, **args}, decision="allow", status="ok",
            risk="low", detail=detail, mode="offline")
    except Exception:
        pass

def _load() -> Dict[str, Any]:
    p = state_path()
    if p.exists():
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(d, dict) and "tasks" in d:
                d.setdefault("runs", []); return d
        except Exception:
            pass
    return {"tasks": {}, "runs": []}

def _save(s: Dict[str, Any]) -> None:
    s["runs"] = (s.get("runs") or [])[-MAX_RUNS:]
    p = state_path(); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")

def _clip(v: Any, n: int = MAX_TEXT) -> str:
    s = str(v or ""); return s if len(s) <= n else s[:n] + "…"

def _slug(name: str) -> str:
    n = re.sub(r"[^a-zA-Z0-9_.:-]+", "-", (name or "").strip()).strip("-")
    return n[:120] or "task"

def _score(solution: str, objective: str = "") -> float:
    if _SCORER is not None:
        try: return float(_SCORER(solution, objective))
        except Exception: pass
    try:
        from brain.lmops_layer import _default_score as _lm
        base = float(_lm(solution))
    except Exception:
        base = float(len(solution.strip()) > 20)
    # objective keyword coverage bonus
    if objective:
        ot = set(re.findall(r"[a-z0-9]+", objective.lower()))
        st = set(re.findall(r"[a-z0-9]+", solution.lower()))
        if ot:
            base += 2.0 * (len(ot & st) / len(ot))
    return round(base, 4)

def _mk(solution: str, objective: str = "") -> Dict[str, Any]:
    sol = _clip(solution, MAX_TEXT).strip()
    return {"id": uuid.uuid4().hex[:8], "solution": sol,
            "score": _score(sol, objective)}


def build_meta_prompt(objective: str, trajectory: List[Dict[str, Any]],
                      k: int = 8) -> str:
    """OPRO-style meta-prompt: objective + scored trajectory + instruction."""
    traj = sorted(trajectory, key=lambda x: float(x.get("score", 0)))[-k:]
    lines = [
        "You are an optimizer. Your task is to generate a new solution that scores higher.",
        f"Objective: {objective}",
        "",
        "Below are some previous solutions and their scores (higher is better):",
    ]
    for t in traj:
        lines.append(f"- score={float(t.get('score',0)):.3f} :: {t.get('solution','')[:300]}")
    lines += [
        "",
        "Generate a new solution that is different from the above and likely to score higher.",
        "New solution:",
    ]
    return "\n".join(lines)


_MUTATE_HINTS = [
    "Be explicit and structured.", "Include step-by-step reasoning.",
    "Use clear output format.", "Address the objective directly.",
    "Add concrete constraints and examples.", "Be concise but complete.",
]

def _propose(objective: str, trajectory: List[Dict[str, Any]],
             rng: random.Random) -> str:
    meta = build_meta_prompt(objective, trajectory)
    if _LLM is not None:
        try:
            out = _LLM(meta)
            if out and out.strip():
                return _clip(out.strip(), MAX_TEXT)
        except Exception:
            pass
    # offline: take best, mutate/improve deterministically
    best = max(trajectory, key=lambda x: float(x.get("score", 0)))["solution"] if trajectory else objective
    s = best.strip()
    # combine top-2 signals
    if len(trajectory) >= 2:
        top2 = sorted(trajectory, key=lambda x: -float(x.get("score", 0)))[:2]
        words = re.findall(r"[A-Za-z0-9_{}.-]+", top2[1]["solution"])
        extra = " ".join(words[:10])
        if extra and extra.lower() not in s.lower():
            s = s + " " + extra
    hint = rng.choice(_MUTATE_HINTS)
    if hint.lower() not in s.lower():
        s = s.rstrip(". ") + ". " + hint
    # ensure objective keywords present
    for kw in re.findall(r"[a-zA-Z]{4,}", objective)[:4]:
        if kw.lower() not in s.lower():
            s = s + f" ({kw})"
            break
    return _clip(re.sub(r"\s+", " ", s).strip(), MAX_TEXT)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def seed_task(name: str, objective: str, solutions: List[str]) -> Dict[str, Any]:
    name = _slug(name); objective = _clip(objective, 4000).strip()
    sols = [_clip(x, MAX_TEXT).strip() for x in solutions if str(x).strip()]
    if not objective:
        return {"ok": False, "error": "objective required"}
    if not sols:
        sols = [objective]  # bootstrap from objective
    traj = [_mk(s, objective) for s in sols[:MAX_TRAJ]]
    traj.sort(key=lambda x: -float(x["score"]))
    s = _load()
    s["tasks"][name] = {"name": name, "objective": objective, "traj": traj,
                        "updated": time.time()}
    _save(s)
    _audit("seed", {"name": name, "n": len(traj)})
    return {"ok": True, "name": name, "count": len(traj),
            "best_score": traj[0]["score"]}


def run_opro(name: str, steps: int = 3, seed: int = 42) -> Dict[str, Any]:
    name = _slug(name)
    try: steps = max(1, min(int(steps), MAX_STEPS))
    except Exception: steps = 3
    s = _load(); rec = s["tasks"].get(name)
    if not rec:
        return {"ok": False, "error": f"task not found: {name} (pehle seed karo)"}
    objective = rec["objective"]; traj = list(rec.get("traj") or [])
    rng = random.Random(seed)
    before = max((t["score"] for t in traj), default=0.0)
    for _ in range(steps):
        cand = _propose(objective, traj, rng)
        item = _mk(cand, objective)
        # avoid exact dup
        if not any(t["solution"] == item["solution"] for t in traj):
            traj.append(item)
        traj.sort(key=lambda x: -float(x["score"]))
        traj = traj[:MAX_TRAJ]
    after = max((t["score"] for t in traj), default=0.0)
    rec["traj"] = traj; rec["updated"] = time.time()
    s["tasks"][name] = rec
    run = {"id": uuid.uuid4().hex[:8], "ts": time.time(), "name": name,
           "steps": steps, "before": before, "after": after}
    s.setdefault("runs", []).append(run); _save(s)
    _audit("run", {"name": name, "steps": steps, "before": before, "after": after})
    return {"ok": True, **run, "best": traj[0] if traj else None}


def best_of(name: str) -> Dict[str, Any]:
    name = _slug(name); s = _load(); rec = s["tasks"].get(name)
    if not rec: return {"ok": False, "error": f"task not found: {name}"}
    traj = rec.get("traj") or []
    if not traj: return {"ok": False, "error": "empty trajectory"}
    b = max(traj, key=lambda x: float(x.get("score", 0)))
    return {"ok": True, "name": name, "objective": rec.get("objective",""), "best": b}

def meta_of(name: str) -> Dict[str, Any]:
    name = _slug(name); s = _load(); rec = s["tasks"].get(name)
    if not rec: return {"ok": False, "error": f"task not found: {name}"}
    return {"ok": True, "name": name,
            "meta": build_meta_prompt(rec.get("objective",""), rec.get("traj") or [])}


# ---------------------------------------------------------------------------
# Views / dispatcher / tool
# ---------------------------------------------------------------------------

def check_view() -> str:
    s = _load()
    return (f"OPRO LAYER v{VERSION} — {SOURCE} ({LICENSE}) | "
            f"tasks={len(s.get('tasks',{}))} runs={len(s.get('runs',[]))} | "
            f"llm={'on' if _LLM else 'offline'} scorer={'hook' if _SCORER else 'lmops+coverage'}")

def history_view(n: int = 10) -> str:
    s = _load(); rows = (s.get("runs") or [])[-n:]
    if not rows: return "OPRO history khali hai."
    lines = ["OPRO history (latest first):"]
    for r in reversed(rows):
        ts = time.strftime("%Y-%m-%d %H:%M", time.localtime(r["ts"]))
        lines.append(f"  {r['id']} {ts} {r['name']} steps={r['steps']} {r['before']:.3f}->{r['after']:.3f}")
    return "\n".join(lines)

def audit_view(n: int = 20) -> str:
    try:
        from brain.super_guard import AuditLog
        rows = AuditLog(audit_path(), "hassan").tail(n)
    except Exception as e:
        return f"❌ audit error: {e}"
    if not rows: return "OPRO audit khali hai."
    lines = ["OPRO audit (latest first):"]
    for r in rows:
        lines.append(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}")
    return "\n".join(lines)

def _parse_parts(spec: str) -> List[str]:
    return [p.strip() for p in re.split(r"\|\||\n", spec or "") if p.strip()]

def handle_opro_command(text: str, raw: str = "") -> Optional[str]:
    t = str(text or "").strip(); parts = t.split(maxsplit=2)
    if not parts or parts[0].lower() != "opro": return None
    sub = parts[1].lower() if len(parts) > 1 else "check"
    rest = parts[2] if len(parts) > 2 else ""
    if sub == "check": return check_view()
    if sub == "history":
        try: n = int(rest.split()[0])
        except Exception: n = 10
        return history_view(n)
    if sub == "audit":
        try: n = int(rest.split()[0])
        except Exception: n = 20
        return audit_view(n)
    if sub == "seed":
        if "::" not in rest: return "❌ opro seed <name> :: objective || s1 || s2"
        name, spec = rest.split("::", 1)
        pp = _parse_parts(spec)
        if not pp: return "❌ objective required"
        r = seed_task(name.strip(), pp[0], pp[1:])
        return (f"OPRO SEED — {r['name']} n={r['count']} best={r['best_score']:.3f}"
                if r.get("ok") else f"❌ {r.get('error')}")
    if sub == "run":
        bits = rest.split()
        if not bits: return "❌ opro run <name> [steps]"
        name = bits[0]; steps = int(bits[1]) if len(bits) > 1 and bits[1].isdigit() else 3
        r = run_opro(name, steps=steps)
        if not r.get("ok"): return f"❌ {r.get('error')}"
        b = r.get("best") or {}
        return (f"OPRO RUN — {r['name']} steps={r['steps']} {r['before']:.3f}->{r['after']:.3f}\n"
                f"BEST [{b.get('score',0):.3f}] {b.get('solution','')[:220]}")
    if sub == "best":
        r = best_of(rest.strip())
        if not r.get("ok"): return f"❌ {r.get('error')}"
        b = r["best"]
        return f"OPRO BEST — {r['name']} [{b['score']:.3f}]\n{b['solution']}"
    if sub == "meta":
        r = meta_of(rest.strip())
        if not r.get("ok"): return f"❌ {r.get('error')}"
        return "OPRO META:\n" + r["meta"]
    return f"❌ {_USAGE}"


def tool_opro(op: str = "check", name: str = "", text: str = "", objective: str = "",
              solutions: str = "", steps: int = 3, limit: int = 10) -> str:
    try:
        op = (op or "check").lower()
        if op == "check": return check_view()
        if op == "history": return history_view(int(limit or 10))
        if op == "audit": return audit_view(int(limit or 20))
        if op == "seed":
            pp = _parse_parts(solutions or text)
            obj = objective or (pp[0] if pp else "")
            sols = pp[1:] if objective else (pp[1:] if pp else [])
            r = seed_task(name or "task", obj, sols)
            return (f"OPRO SEED {r['name']} best={r['best_score']:.3f}" if r.get("ok") else f"❌ {r.get('error')}")
        if op == "run":
            r = run_opro(name, steps=int(steps or 3))
            if not r.get("ok"): return f"❌ {r.get('error')}"
            b = r.get("best") or {}
            return f"OPRO RUN {r['before']:.3f}->{r['after']:.3f} best=[{b.get('score',0):.3f}] {b.get('solution','')[:200]}"
        if op == "best":
            r = best_of(name)
            return (f"[{r['best']['score']:.3f}] {r['best']['solution']}" if r.get("ok") else f"❌ {r.get('error')}")
        if op == "meta":
            r = meta_of(name); return r["meta"] if r.get("ok") else f"❌ {r.get('error')}"
        return f"❌ {_USAGE}"
    except Exception as e:
        return f"❌ opro error: {e}"


__all__ = ["VERSION","SOURCE","LICENSE","set_llm","set_scorer","seed_task","run_opro",
           "best_of","meta_of","build_meta_prompt","check_view","history_view","audit_view",
           "handle_opro_command","tool_opro"]
