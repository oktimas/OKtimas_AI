"""EvoPrompt Layer v1.0 — brain/evoprompt_layer.py

Feature adopted: beeevita/EvoPrompt (**MIT**, Microsoft Corporation) —
house-impl, upstream code copied nahi. Paper: "Connecting Large Language
Models with Evolutionary Algorithms Yields Powerful Prompt Optimizers"
(Guo et al., ICLR 2024).

EvoPrompt ka core idea: prompts ki **population** ko evolutionary
operators se improve karo — LLM operators + task-score based selection:

  * GA (Genetic Algorithm): roulette/random/tournament select ->
    crossover + mutation -> evaluate -> top-N update.
  * DE (Differential Evolution): donor prompts se mutate/crossover ->
    replace only if better (per-slot selection).

Upstream LLM-heavy stack (GPT/Alpaca + dataset eval) ki jagah
**stdlib-only house port** — offline, deterministic, zero API key:

  * heuristic mutation/crossover operators (token swap, clause splice,
    instruction tighten, example-slot inject, paraphrase templates) —
    LLM hook se replace/augment ho sakte hain
  * scorer: reuse `brain.lmops_layer._default_score` by default
    (duplicate scoring logic nahi) ya `set_scorer(fn)` hook
  * population state persisted (brain/data/evoprompt_state.json)
  * run history + redacted audit

Commands (via handle_evoprompt_command, `evoprompt ...`):
    evoprompt check
    evoprompt seed <name> :: p1 || p2 || p3
    evoprompt show <name>
    evoprompt run <name> [ga|de] [steps] [pop]
    evoprompt best <name>
    evoprompt history [n] | evoprompt audit [n]
"""
from __future__ import annotations

import json
import os
import random
import re
import time
import uuid
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/beeevita/EvoPrompt"
LICENSE = "MIT"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "evoprompt_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "evoprompt_audit.jsonl"

MAX_TEXT = 20_000
MAX_POP = 20
MAX_STEPS = 15
MAX_RUNS = 300

_USAGE = ("evoprompt: check | seed <name> :: p1 || p2 || p3 | show <name> | "
          "run <name> [ga|de] [steps] [pop] | best <name> | history [n] | audit [n]")

_LLM: Optional[Callable[[str, str], str]] = None
_SCORER: Optional[Callable[[str], float]] = None


def set_llm(fn: Optional[Callable[[str, str], str]]) -> None:
    """Optional LLM hook: fn(op, prompt) -> str. op in {mutate,crossover}."""
    global _LLM
    _LLM = fn


def set_scorer(fn: Optional[Callable[[str], float]]) -> None:
    """Optional scorer: fn(prompt) -> float (higher=better)."""
    global _SCORER
    _SCORER = fn


def state_path() -> Path:
    return Path(os.environ.get("OKTIMAS_EVOPROMPT_STATE") or _STATE_DEFAULT)


def audit_path() -> Path:
    return Path(os.environ.get("OKTIMAS_EVOPROMPT_AUDIT") or _AUDIT_DEFAULT)


def _audit(op: str, args: Dict[str, Any], detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), "hassan").record(
            "evoprompt", {"op": op, **args},
            decision="allow", status="ok", risk="low",
            detail=detail, mode="offline")
    except Exception:
        pass


def _load() -> Dict[str, Any]:
    p = state_path()
    if p.exists():
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(data, dict) and "pops" in data:
                data.setdefault("runs", [])
                return data
        except Exception:
            pass
    return {"pops": {}, "runs": []}


def _save(s: Dict[str, Any]) -> None:
    s["runs"] = (s.get("runs") or [])[-MAX_RUNS:]
    p = state_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(s, indent=2, ensure_ascii=False),
                 encoding="utf-8")


def _clip(v: Any, n: int = MAX_TEXT) -> str:
    s = str(v or "")
    return s if len(s) <= n else s[:n] + "…"


def _slug(name: str) -> str:
    n = re.sub(r"[^a-zA-Z0-9_.:-]+", "-", (name or "").strip()).strip("-")
    return n[:120] or "pop"


def _score(prompt: str) -> float:
    if _SCORER is not None:
        try:
            return float(_SCORER(prompt))
        except Exception:
            pass
    # reuse lmops scorer (no duplication)
    try:
        from brain.lmops_layer import _default_score as _lm_score
        return float(_lm_score(prompt))
    except Exception:
        # tiny fallback
        p = (prompt or "").strip()
        return float(len(p) > 20) + p.count("{{") * 0.5


def _mk(prompt: str) -> Dict[str, Any]:
    p = _clip(prompt, MAX_TEXT).strip()
    return {"id": uuid.uuid4().hex[:8], "prompt": p, "score": _score(p)}


# ---------------------------------------------------------------------------
# Evolution operators (offline heuristics; LLM hook optional)
# ---------------------------------------------------------------------------

_MUTATE_SUFFIXES = [
    " Return the answer in a clear, structured format.",
    " Be specific and avoid vague wording.",
    " Think step by step before answering.",
    " Output only the final answer after reasoning.",
    " Use the given input variables exactly as provided.",
]

def _mutate_one(prompt: str, rng: random.Random) -> str:
    if _LLM is not None:
        try:
            out = _LLM("mutate", prompt)
            if out and out.strip() and out.strip() != prompt.strip():
                return _clip(out.strip(), MAX_TEXT)
        except Exception:
            pass
    p = prompt.strip()
    ops = []
    # tighten whitespace / bullets
    ops.append(lambda s: re.sub(r"\s+", " ", s).strip())
    # add instruction suffix
    ops.append(lambda s: s + rng.choice(_MUTATE_SUFFIXES)
               if not any(x in s.lower() for x in ("step by step", "format", "specific"))
               else s)
    # replace vague words
    ops.append(lambda s: re.sub(r"\b(do the thing|stuff|something)\b",
                                "complete the task", s, flags=re.I))
    # ensure variable placeholder hint
    ops.append(lambda s: s + " Use {{input}} as the input."
               if "{{" not in s and "{" not in s else s)
    # split into sentences and shuffle middle (mild)
    def _shuffle_mid(s: str) -> str:
        parts = [x.strip() for x in re.split(r"(?<=[.!?])\s+", s) if x.strip()]
        if len(parts) >= 3:
            mid = parts[1:-1]
            rng.shuffle(mid)
            return " ".join([parts[0]] + mid + [parts[-1]])
        return s
    ops.append(_shuffle_mid)
    fn = rng.choice(ops)
    out = fn(p)
    if out.strip() == p.strip():
        out = p + rng.choice(_MUTATE_SUFFIXES)
    return _clip(out.strip(), MAX_TEXT)


def _crossover(a: str, b: str, rng: random.Random) -> str:
    if _LLM is not None:
        try:
            out = _LLM("crossover", a + "\n---\n" + b)
            if out and out.strip():
                return _clip(out.strip(), MAX_TEXT)
        except Exception:
            pass
    sa = [x.strip() for x in re.split(r"(?<=[.!?])\s+|\n+", a) if x.strip()]
    sb = [x.strip() for x in re.split(r"(?<=[.!?])\s+|\n+", b) if x.strip()]
    if not sa:
        return b
    if not sb:
        return a
    cut_a = max(1, len(sa) // 2)
    cut_b = max(1, len(sb) // 2)
    if rng.random() < 0.5:
        child = sa[:cut_a] + sb[cut_b:]
    else:
        child = sb[:cut_b] + sa[cut_a:]
    # dedupe while preserving order
    seen = set()
    out = []
    for s in child:
        k = s.lower()
        if k in seen:
            continue
        seen.add(k)
        out.append(s)
    return _clip(" ".join(out).strip() or a, MAX_TEXT)


# ---------------------------------------------------------------------------
# GA / DE
# ---------------------------------------------------------------------------

def _select_parent(pop: List[Dict[str, Any]], rng: random.Random,
                   mode: str = "wheel") -> Dict[str, Any]:
    if not pop:
        raise ValueError("empty population")
    if mode == "random":
        return rng.choice(pop)
    if mode == "tour":
        k = min(3, len(pop))
        return max(rng.sample(pop, k), key=lambda x: x["score"])
    # wheel (roulette) on shifted scores
    scores = [max(0.01, float(p["score"]) - min(x["score"] for x in pop) + 0.01)
              for p in pop]
    total = sum(scores)
    r = rng.random() * total
    acc = 0.0
    for p, w in zip(pop, scores):
        acc += w
        if acc >= r:
            return p
    return pop[-1]


def evolve_ga(pop: List[Dict[str, Any]], steps: int = 3,
              rng: Optional[random.Random] = None,
              select_mode: str = "wheel") -> List[Dict[str, Any]]:
    rng = rng or random.Random(42)
    pop = [dict(p) for p in pop]
    for _ in range(max(1, steps)):
        new = list(pop)
        target = len(pop)
        while len(new) < target * 2:
            p1 = _select_parent(pop, rng, select_mode)
            p2 = _select_parent(pop, rng, select_mode)
            child = _crossover(p1["prompt"], p2["prompt"], rng)
            if rng.random() < 0.7:
                child = _mutate_one(child, rng)
            new.append(_mk(child))
        # top-N
        new.sort(key=lambda x: (-float(x["score"]), x["id"]))
        pop = new[:target]
    return pop


def evolve_de(pop: List[Dict[str, Any]], steps: int = 3,
              rng: Optional[random.Random] = None) -> List[Dict[str, Any]]:
    rng = rng or random.Random(42)
    pop = [dict(p) for p in pop]
    for _ in range(max(1, steps)):
        for i in range(len(pop)):
            # donors: best + two random different
            best = max(pop, key=lambda x: x["score"])
            others = [p for j, p in enumerate(pop) if j != i]
            if len(others) < 2:
                continue
            r1, r2 = rng.sample(others, 2)
            # DE-style: combine best with difference signal (textual)
            mutated = _crossover(best["prompt"], r1["prompt"], rng)
            mutated = _mutate_one(mutated + " " + r2["prompt"][:120], rng)
            cand = _mk(mutated)
            if cand["score"] >= pop[i]["score"]:
                pop[i] = cand
    pop.sort(key=lambda x: (-float(x["score"]), x["id"]))
    return pop


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def seed_population(name: str, prompts: List[str]) -> Dict[str, Any]:
    name = _slug(name)
    cleaned = [_clip(p, MAX_TEXT).strip() for p in prompts if str(p).strip()]
    cleaned = cleaned[:MAX_POP]
    if len(cleaned) < 2:
        return {"ok": False, "error": "kam se kam 2 prompts chahiye (|| se alag)"}
    pop = [_mk(p) for p in cleaned]
    pop.sort(key=lambda x: (-float(x["score"]), x["id"]))
    s = _load()
    s["pops"][name] = {"name": name, "updated": time.time(), "pop": pop}
    _save(s)
    _audit("seed", {"name": name, "n": len(pop)})
    return {"ok": True, "name": name, "count": len(pop),
            "best_score": pop[0]["score"]}


def show_population(name: str) -> Dict[str, Any]:
    name = _slug(name)
    s = _load()
    rec = s["pops"].get(name)
    if not rec:
        return {"ok": False, "error": f"population not found: {name}"}
    return {"ok": True, "name": name, "count": len(rec.get("pop", [])),
            "pop": rec.get("pop", [])}


def run_evolution(name: str, algo: str = "ga", steps: int = 3,
                  pop_size: Optional[int] = None,
                  seed: int = 42) -> Dict[str, Any]:
    name = _slug(name)
    algo = (algo or "ga").lower()
    if algo not in ("ga", "de"):
        algo = "ga"
    try:
        steps = max(1, min(int(steps), MAX_STEPS))
    except Exception:
        steps = 3
    s = _load()
    rec = s["pops"].get(name)
    if not rec:
        return {"ok": False, "error": f"population not found: {name} (pehle seed karo)"}
    pop = list(rec.get("pop") or [])
    if pop_size:
        try:
            pop_size = max(2, min(int(pop_size), MAX_POP))
            pop = pop[:pop_size]
        except Exception:
            pass
    rng = random.Random(seed)
    before = max((p["score"] for p in pop), default=0.0)
    if algo == "de":
        pop2 = evolve_de(pop, steps=steps, rng=rng)
    else:
        pop2 = evolve_ga(pop, steps=steps, rng=rng)
    after = max((p["score"] for p in pop2), default=0.0)
    rec["pop"] = pop2
    rec["updated"] = time.time()
    rec["last_algo"] = algo
    rec["last_steps"] = steps
    s["pops"][name] = rec
    run = {"id": uuid.uuid4().hex[:8], "ts": time.time(), "name": name,
           "algo": algo, "steps": steps, "before": before, "after": after}
    s.setdefault("runs", []).append(run)
    _save(s)
    _audit("run", {"name": name, "algo": algo, "steps": steps,
                   "before": before, "after": after})
    return {"ok": True, **run, "best": pop2[0] if pop2 else None,
            "count": len(pop2)}


def best_prompt(name: str) -> Dict[str, Any]:
    r = show_population(name)
    if not r.get("ok"):
        return r
    pop = r.get("pop") or []
    if not pop:
        return {"ok": False, "error": "empty population"}
    b = max(pop, key=lambda x: float(x.get("score", 0)))
    return {"ok": True, "name": _slug(name), "best": b}


# ---------------------------------------------------------------------------
# Views / dispatcher / tool
# ---------------------------------------------------------------------------

def check_view() -> str:
    s = _load()
    return (f"EVOPROMPT LAYER v{VERSION} — {SOURCE} ({LICENSE}) | "
            f"pops={len(s.get('pops', {}))} runs={len(s.get('runs', []))} | "
            f"algos=ga,de | scorer={'hook' if _SCORER else 'lmops-heuristic'} | "
            f"llm={'on' if _LLM else 'offline'}")


def history_view(n: int = 10) -> str:
    s = _load()
    rows = (s.get("runs") or [])[-n:]
    if not rows:
        return "EVOPROMPT history khali hai."
    lines = ["EVOPROMPT history (latest first):"]
    for r in reversed(rows):
        ts = time.strftime("%Y-%m-%d %H:%M", time.localtime(r["ts"]))
        lines.append(f"  {r['id']} {ts} {r['algo']} {r['name']} "
                     f"{r['before']:.3f}->{r['after']:.3f}")
    return "\n".join(lines)


def audit_view(n: int = 20) -> str:
    try:
        from brain.super_guard import AuditLog
        rows = AuditLog(audit_path(), "hassan").tail(n)
    except Exception as e:
        return f"❌ audit error: {e}"
    if not rows:
        return "EVOPROMPT audit khali hai."
    lines = ["EVOPROMPT audit (latest first):"]
    for r in rows:
        lines.append(
            f"  {r.get('ts_utc','')} {r.get('tool','')} "
            f"{r.get('arguments',{}).get('op','')} {r.get('status','')}")
    return "\n".join(lines)


def _parse_prompts(spec: str) -> List[str]:
    return [p.strip() for p in re.split(r"\|\||\n", spec or "") if p.strip()]


def handle_evoprompt_command(text: str, raw: str = "") -> Optional[str]:
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("evoprompt", "evo"):
        return None
    sub = parts[1].lower() if len(parts) > 1 else "check"
    rest = parts[2] if len(parts) > 2 else ""
    if sub == "check":
        return check_view()
    if sub == "history":
        try:
            n = int(rest.split()[0])
        except Exception:
            n = 10
        return history_view(n)
    if sub == "audit":
        try:
            n = int(rest.split()[0])
        except Exception:
            n = 20
        return audit_view(n)
    if sub == "seed":
        if "::" not in rest:
            return "❌ evoprompt seed <name> :: p1 || p2 || p3"
        name, spec = rest.split("::", 1)
        r = seed_population(name.strip(), _parse_prompts(spec))
        if not r.get("ok"):
            return f"❌ {r.get('error')}"
        return f"EVOPROMPT SEED — {r['name']} pop={r['count']} best={r['best_score']:.3f}"
    if sub == "show":
        r = show_population(rest.strip())
        if not r.get("ok"):
            return f"❌ {r.get('error')}"
        lines = [f"EVOPROMPT SHOW — {r['name']} ({r['count']}):"]
        for i, p in enumerate(r["pop"][:10], 1):
            lines.append(f"  {i}. [{p['score']:.3f}] {p['prompt'][:120]}")
        return "\n".join(lines)
    if sub == "best":
        r = best_prompt(rest.strip())
        if not r.get("ok"):
            return f"❌ {r.get('error')}"
        b = r["best"]
        return f"EVOPROMPT BEST — {r['name']} [{b['score']:.3f}]\n{b['prompt']}"
    if sub == "run":
        bits = rest.split()
        if not bits:
            return "❌ evoprompt run <name> [ga|de] [steps] [pop]"
        name = bits[0]
        algo = "ga"
        steps = 3
        pop_size = None
        for b in bits[1:]:
            bl = b.lower()
            if bl in ("ga", "de"):
                algo = bl
            elif b.isdigit():
                n = int(b)
                if steps == 3 and n <= MAX_STEPS:
                    steps = n
                else:
                    pop_size = n
        r = run_evolution(name, algo=algo, steps=steps, pop_size=pop_size)
        if not r.get("ok"):
            return f"❌ {r.get('error')}"
        b = r.get("best") or {}
        return (f"EVOPROMPT RUN — {r['name']} {r['algo']} steps={r['steps']} "
                f"{r['before']:.3f}->{r['after']:.3f}\nBEST [{b.get('score',0):.3f}] {b.get('prompt','')[:200]}")
    return f"❌ {_USAGE}"


def tool_evoprompt(op: str = "check", name: str = "", text: str = "",
                   prompts: str = "", algo: str = "ga", steps: int = 3,
                   pop: int = 6, limit: int = 10) -> str:
    try:
        op = (op or "check").lower()
        if op == "check":
            return check_view()
        if op == "history":
            return history_view(int(limit or 10))
        if op == "audit":
            return audit_view(int(limit or 20))
        if op == "seed":
            r = seed_population(name or "default", _parse_prompts(prompts or text))
            return (f"EVOPROMPT SEED {r['name']} pop={r['count']} best={r['best_score']:.3f}"
                    if r.get("ok") else f"❌ {r.get('error')}")
        if op == "show":
            r = show_population(name)
            if not r.get("ok"):
                return f"❌ {r.get('error')}"
            return json.dumps([{"score": p["score"], "prompt": p["prompt"][:200]}
                               for p in r["pop"][:10]], ensure_ascii=False)
        if op == "best":
            r = best_prompt(name)
            if not r.get("ok"):
                return f"❌ {r.get('error')}"
            b = r["best"]
            return f"[{b['score']:.3f}] {b['prompt']}"
        if op == "run":
            r = run_evolution(name, algo=algo, steps=int(steps or 3),
                              pop_size=int(pop or 6))
            if not r.get("ok"):
                return f"❌ {r.get('error')}"
            b = r.get("best") or {}
            return (f"EVOPROMPT RUN {r['algo']} {r['before']:.3f}->{r['after']:.3f} "
                    f"best=[{b.get('score',0):.3f}] {b.get('prompt','')[:200]}")
        return f"❌ {_USAGE}"
    except Exception as e:
        return f"❌ evoprompt error: {e}"


__all__ = [
    "VERSION", "SOURCE", "LICENSE",
    "set_llm", "set_scorer", "seed_population", "show_population",
    "run_evolution", "best_prompt", "evolve_ga", "evolve_de",
    "check_view", "history_view", "audit_view",
    "handle_evoprompt_command", "tool_evoprompt",
]
