"""LMOps Layer v1.0 — brain/lmops_layer.py

Feature adopted: microsoft/LMOps (**MIT**, Microsoft Corporation) —
house-impl, upstream code copied nahi. LMOps ek research monorepo hai
("General technology for enabling AI capabilities w/ LLMs and MLLMs");
ye layer uske OKTIMAS-relevant prompt-ops ideas ko native banata hai:

  * Prompt registry + versioning (Promptist / prompt-optimization idea):
    named prompt templates, vars, versions, tags — render + best-pick.
  * Structured Prompting (structured_prompting): long context ko sections
    + example budget mein pack karo (1k-example scaling ka offline shape)
    — deterministic token-budget approx (char/4).
  * Exemplar selection (ced_icl / uprise / llm_retriever idea, offline):
    relevance (keyword overlap) + diversity (MMR-lite) se demos pick.
  * Prompt optimization loop (prompt_optimization / Promptist idea):
    candidates score karo (hookable scorer), best version keep karo.

Upstream ML training stacks (RL/RLHF/retriever models/CUDA) ki jagah
**stdlib-only house port** — offline, zero API key, pure local.
Optional scorer hook: `set_scorer(fn(prompt, inp) -> float)`.

NOTE: repo mein pehle se `awesome_llmops_integration.py` (tensorchord
Awesome-LLMOps, alag cheez, sirf stub adapter) maujood hai — ye layer
Microsoft LMOps research concepts ka alag native module hai.

Commands (via handle_lmops_command, `lmops ...`):
    lmops check
    lmops put <name> :: <template>      # prompt save/version
    lmops get <name>                    # latest render-ready
    lmops list
    lmops render <name> :: k=v,k=v      # vars render
    lmops pack <text> [budget_chars]    # structured prompt packing
    lmops select <query> :: ex1||ex2||ex3 [k]  # exemplar selection
    lmops score <name> :: candidate     # score + maybe promote best
    lmops history [n] | lmops audit [n]
"""
from __future__ import annotations

import json
import os
import re
import time
import uuid
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/microsoft/LMOps"
LICENSE = "MIT"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "lmops_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "lmops_audit.jsonl"

MAX_TEXT = 60_000
MAX_NAME = 120
MAX_PROMPTS = 400
MAX_VERSIONS = 50
MAX_RUNS = 400
MAX_EXAMPLES = 200

_USAGE = ("lmops: check | put <name> :: <template> | get <name> | list | "
          "render <name> :: k=v,k=v | pack <text> [budget_chars] | "
          "select <query> :: ex1||ex2||ex3 [k] | score <name> :: candidate | "
          "history [n] | audit [n]")

_SCORER: Optional[Callable[[str, str], float]] = None


def set_scorer(fn: Optional[Callable[[str, str], float]]) -> None:
    """Optional scorer: fn(prompt, sample_input='') -> float (higher=better)."""
    global _SCORER
    _SCORER = fn


def state_path() -> Path:
    return Path(os.environ.get("OKTIMAS_LMOPS_STATE") or _STATE_DEFAULT)


def audit_path() -> Path:
    return Path(os.environ.get("OKTIMAS_LMOPS_AUDIT") or _AUDIT_DEFAULT)


def _audit(op: str, args: Dict[str, Any], detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), "hassan").record(
            "lmops", {"op": op, **args},
            decision="allow", status="ok", risk="low",
            detail=detail, mode="offline")
    except Exception:
        pass


def _load() -> Dict[str, Any]:
    p = state_path()
    if p.exists():
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(data, dict) and "prompts" in data:
                data.setdefault("runs", [])
                return data
        except Exception:
            pass
    return {"prompts": {}, "runs": []}


def _save(s: Dict[str, Any]) -> None:
    # cap
    if len(s["prompts"]) > MAX_PROMPTS:
        # oldest-drop by first version ts
        items = sorted(s["prompts"].items(),
                       key=lambda kv: kv[1].get("updated", 0))
        s["prompts"] = dict(items[-MAX_PROMPTS:])
    for v in s["prompts"].values():
        v["versions"] = (v.get("versions") or [])[-MAX_VERSIONS:]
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
    return n[:MAX_NAME] or "prompt"


def _tokens(text: str) -> List[str]:
    return re.findall(r"[a-z0-9]+", (text or "").lower())


# ---------------------------------------------------------------------------
# 1) Prompt registry + versioning (Promptist / prompt_optimization shape)
# ---------------------------------------------------------------------------

def put_prompt(name: str, template: str, tags: Optional[List[str]] = None,
               note: str = "") -> Dict[str, Any]:
    name = _slug(name)
    template = _clip(template, MAX_TEXT).strip()
    if not template:
        return {"ok": False, "error": "template required"}
    s = _load()
    rec = s["prompts"].setdefault(name, {
        "name": name, "tags": [], "best_score": None,
        "best_version": None, "versions": [], "updated": 0,
    })
    ver = {
        "id": uuid.uuid4().hex[:8],
        "n": len(rec["versions"]) + 1,
        "ts": time.time(),
        "template": template,
        "score": None,
        "note": _clip(note, 300),
    }
    rec["versions"].append(ver)
    if tags:
        rec["tags"] = sorted(set(rec.get("tags", [])) |
                             {str(t).strip().lower() for t in tags if str(t).strip()})
    rec["updated"] = ver["ts"]
    # best follows latest jab tak koi explicit score set na ho;
    # score_candidate() promote karega jab scored version behtar ho.
    if rec.get("best_score") is None:
        rec["best_version"] = ver["id"]
    _save(s)
    _audit("put", {"name": name, "ver": ver["n"], "chars": len(template)})
    return {"ok": True, "name": name, "version": ver["n"], "id": ver["id"]}


def get_prompt(name: str) -> Dict[str, Any]:
    name = _slug(name)
    s = _load()
    rec = s["prompts"].get(name)
    if not rec:
        return {"ok": False, "error": f"prompt not found: {name}"}
    best_id = rec.get("best_version")
    ver = None
    for v in reversed(rec.get("versions") or []):
        if v["id"] == best_id:
            ver = v
            break
    if ver is None and rec.get("versions"):
        ver = rec["versions"][-1]
    return {"ok": True, "name": name, "tags": rec.get("tags", []),
            "best_score": rec.get("best_score"), "version": ver}


def list_prompts() -> Dict[str, Any]:
    s = _load()
    rows = []
    for name, rec in sorted(s["prompts"].items()):
        rows.append({"name": name,
                     "versions": len(rec.get("versions") or []),
                     "best_score": rec.get("best_score"),
                     "tags": rec.get("tags", [])})
    return {"ok": True, "count": len(rows), "prompts": rows}


def render_prompt(name: str, variables: Dict[str, str]) -> Dict[str, Any]:
    got = get_prompt(name)
    if not got.get("ok"):
        return got
    tpl = str((got.get("version") or {}).get("template") or "")
    def repl(m: re.Match) -> str:
        k = m.group(1).strip()
        return str(variables.get(k, m.group(0)))
    rendered = re.sub(r"\{\{\s*([a-zA-Z0-9_.-]+)\s*\}\}", repl, tpl)
    # also support {name} single-brace
    def repl2(m: re.Match) -> str:
        k = m.group(1).strip()
        return str(variables.get(k, m.group(0)))
    rendered = re.sub(r"\{([a-zA-Z0-9_.-]+)\}", repl2, rendered)
    return {"ok": True, "name": got["name"], "rendered": rendered,
            "vars_used": list(variables.keys())}


# ---------------------------------------------------------------------------
# 2) Structured Prompting — section/budget packer (long-context scaling)
# ---------------------------------------------------------------------------

def pack_structured(text: str, budget_chars: int = 4000,
                    section: str = "CONTEXT") -> Dict[str, Any]:
    """Structured prompting: text ko budget mein pack (deterministic).

    Upstream idea: structured groups se 1k examples scale karna. Yahan
    offline char-budget packer: sentences ko priority-order mein rakho,
    budget cross na ho, overflow count report karo.
    """
    text = _clip(text, MAX_TEXT).strip()
    if not text:
        return {"ok": False, "error": "text required"}
    try:
        budget_chars = max(200, min(int(budget_chars), MAX_TEXT))
    except Exception:
        budget_chars = 4000
    parts = [p.strip() for p in re.split(r"\n{2,}|(?<=[.!?])\s+", text)
             if p.strip()]
    kept: List[str] = []
    used = 0
    for p in parts:
        cost = len(p) + 2
        if used + cost > budget_chars and kept:
            continue
        if not kept and cost > budget_chars:
            kept.append(p[:budget_chars])
            used = budget_chars
            break
        if used + cost <= budget_chars:
            kept.append(p)
            used += cost
    dropped = max(0, len(parts) - len(kept))
    packed = f"### {section}\n" + "\n".join(f"- {p}" for p in kept)
    approx_tokens = max(1, used // 4)
    return {"ok": True, "section": section, "budget_chars": budget_chars,
            "used_chars": used, "approx_tokens": approx_tokens,
            "kept": len(kept), "dropped": dropped, "packed": packed}


# ---------------------------------------------------------------------------
# 3) Exemplar selection (CED/UPRISE idea — offline relevance+diversity)
# ---------------------------------------------------------------------------

def _score_relevance(query: str, ex: str) -> float:
    qt = set(_tokens(query))
    et = set(_tokens(ex))
    if not qt or not et:
        return 0.0
    overlap = len(qt & et)
    return overlap / max(1, len(qt)) + 0.2 * (overlap / max(1, len(et)))


def select_exemplars(query: str, examples: List[str],
                     k: int = 3) -> Dict[str, Any]:
    """MMR-lite: relevance zyada, redundancy kam (offline)."""
    q = _clip(query, 4000).strip()
    if not q:
        return {"ok": False, "error": "query required"}
    pool = [str(e).strip() for e in (examples or []) if str(e).strip()]
    pool = pool[:MAX_EXAMPLES]
    if not pool:
        return {"ok": False, "error": "examples required"}
    try:
        k = max(1, min(int(k), len(pool), 20))
    except Exception:
        k = min(3, len(pool))
    scored = [(i, ex, _score_relevance(q, ex)) for i, ex in enumerate(pool)]
    scored.sort(key=lambda x: (-x[2], x[0]))
    picked: List[Tuple[int, str, float]] = []
    picked_tokens: List[set] = []
    while len(picked) < k and scored:
        best = None
        best_val = -1e9
        for item in scored:
            i, ex, rel = item
            et = set(_tokens(ex))
            redundancy = 0.0
            if picked_tokens:
                redundancy = max((len(et & pt) / max(1, len(et | pt)))
                                 for pt in picked_tokens)
            val = rel - 0.6 * redundancy
            if val > best_val:
                best_val, best = val, item
        if best is None:
            break
        picked.append(best)
        picked_tokens.append(set(_tokens(best[1])))
        scored = [x for x in scored if x[0] != best[0]]
    return {"ok": True, "query": q, "k": len(picked),
            "selected": [{"index": i, "score": round(sc, 4), "text": ex}
                         for i, ex, sc in picked]}


# ---------------------------------------------------------------------------
# 4) Prompt optimization / scoring (Promptist / APO idea)
# ---------------------------------------------------------------------------

def _default_score(prompt: str, sample: str = "") -> float:
    """Heuristic scorer (offline): clear, specific, structured = better."""
    p = (prompt or "").strip()
    if not p:
        return 0.0
    score = 1.0
    # structure signals
    if re.search(r"\{\{?\w+\}?\}", p):
        score += 1.5  # variables
    if re.search(r"(?m)^(#|##|###|\d+\.|[-*])\s", p):
        score += 1.0  # headings/lists
    if re.search(r"\b(example|format|output|json|step|must|should)\b", p, re.I):
        score += 1.0
    # length sweet spot
    n = len(p)
    if 60 <= n <= 2000:
        score += 1.0
    elif n < 20:
        score -= 1.0
    elif n > 8000:
        score -= 0.5
    # vagueness penalty
    vague = len(re.findall(r"\b(something|stuff|maybe|etc|whatever)\b", p, re.I))
    score -= 0.3 * vague
    return round(max(0.0, score), 4)


def score_candidate(name: str, candidate: str,
                    sample: str = "") -> Dict[str, Any]:
    """Score candidate; agar best se behtar ho to promote karo."""
    name = _slug(name)
    cand = _clip(candidate, MAX_TEXT).strip()
    if not cand:
        return {"ok": False, "error": "candidate required"}
    if _SCORER is not None:
        try:
            sc = float(_SCORER(cand, sample))
        except Exception:
            sc = _default_score(cand, sample)
    else:
        sc = _default_score(cand, sample)
    s = _load()
    rec = s["prompts"].get(name)
    promoted = False
    if rec is None:
        # auto-create prompt with this candidate
        put_prompt(name, cand, note="auto-created by score")
        s = _load()
        rec = s["prompts"][name]
    # record as a version with score
    ver = {
        "id": uuid.uuid4().hex[:8],
        "n": len(rec["versions"]) + 1,
        "ts": time.time(),
        "template": cand,
        "score": sc,
        "note": "scored-candidate",
    }
    rec["versions"].append(ver)
    old = rec.get("best_score")
    if old is None or sc >= float(old):
        rec["best_score"] = sc
        rec["best_version"] = ver["id"]
        promoted = True
    rec["updated"] = ver["ts"]
    _save(s)
    _audit("score", {"name": name, "score": sc, "promoted": promoted},
           detail=_clip(cand, 120))
    return {"ok": True, "name": name, "score": sc, "promoted": promoted,
            "best_score": rec["best_score"], "version": ver["n"]}


# ---------------------------------------------------------------------------
# Views + commands
# ---------------------------------------------------------------------------

def check_view() -> str:
    s = _load()
    return (f"LMOPS LAYER v{VERSION} — {SOURCE} ({LICENSE}) | "
            f"prompts={len(s['prompts'])} runs={len(s.get('runs', []))} | "
            f"scorer={'hook' if _SCORER else 'heuristic'} | "
            f"caps=structured-prompting,exemplar-select,prompt-registry,prompt-opt")


def history_view(n: int = 10) -> str:
    s = _load()
    rows = (s.get("runs") or [])[-n:]
    if not rows:
        return "LMOPS history khali hai."
    lines = ["LMOPS history (latest first):"]
    for r in reversed(rows):
        ts = time.strftime("%Y-%m-%d %H:%M", time.localtime(r["ts"]))
        lines.append(f"  {r['id']} {ts} {r['op']} :: {r.get('detail','')[:80]}")
    return "\n".join(lines)


def audit_view(n: int = 20) -> str:
    try:
        from brain.super_guard import AuditLog
        rows = AuditLog(audit_path(), "hassan").tail(n)
    except Exception as e:
        return f"❌ audit error: {e}"
    if not rows:
        return "LMOPS audit khali hai."
    lines = ["LMOPS audit (latest first):"]
    for r in rows:
        lines.append(
            f"  {r.get('ts_utc','')} {r.get('tool','')} "
            f"{r.get('arguments',{}).get('op','')} {r.get('status','')}")
    return "\n".join(lines)


def _log_run(op: str, detail: str) -> None:
    s = _load()
    s.setdefault("runs", []).append({
        "id": uuid.uuid4().hex[:8], "ts": time.time(),
        "op": op, "detail": _clip(detail, 200),
    })
    _save(s)


def _parse_vars(spec: str) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for part in re.split(r"[,\n]", spec or ""):
        if "=" in part:
            k, v = part.split("=", 1)
            k = k.strip()
            if k:
                out[k] = v.strip()
    return out


def handle_lmops_command(text: str, raw: str = "") -> Optional[str]:
    """master_brain route: `lmops ...` (nahi mila to None)."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0].lower() != "lmops":
        return None
    sub = parts[1].lower() if len(parts) > 1 else "check"
    rest = parts[2] if len(parts) > 2 else ""
    if sub == "check":
        return check_view()
    if sub == "list":
        r = list_prompts()
        if not r["prompts"]:
            return "LMOPS prompts khali hain."
        lines = [f"LMOPS prompts ({r['count']}):"]
        for p in r["prompts"]:
            lines.append(f"  - {p['name']} v={p['versions']} "
                         f"best={p['best_score']} tags={p['tags']}")
        return "\n".join(lines)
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
    if sub == "put":
        if "::" not in rest:
            return "❌ lmops put <name> :: <template>"
        name, tpl = rest.split("::", 1)
        r = put_prompt(name.strip(), tpl.strip())
        if not r.get("ok"):
            return f"❌ {r.get('error')}"
        _log_run("put", name.strip())
        return f"LMOPS PUT — {r['name']} v{r['version']} ({r['id']})"
    if sub == "get":
        if not rest.strip():
            return "❌ lmops get <name>"
        r = get_prompt(rest.strip())
        if not r.get("ok"):
            return f"❌ {r.get('error')}"
        v = r.get("version") or {}
        return (f"LMOPS GET — {r['name']} v{v.get('n')} "
                f"score={v.get('score')}\n{v.get('template','')}")
    if sub == "render":
        if "::" not in rest:
            return "❌ lmops render <name> :: k=v,k=v"
        name, spec = rest.split("::", 1)
        r = render_prompt(name.strip(), _parse_vars(spec))
        if not r.get("ok"):
            return f"❌ {r.get('error')}"
        _log_run("render", name.strip())
        return f"LMOPS RENDER — {r['name']}\n{r['rendered']}"
    if sub == "pack":
        bits = rest.rsplit(maxsplit=1)
        budget = 4000
        body = rest
        if len(bits) == 2 and bits[1].isdigit():
            budget = int(bits[1])
            body = bits[0]
        r = pack_structured(body, budget_chars=budget)
        if not r.get("ok"):
            return f"❌ {r.get('error')}"
        _log_run("pack", f"kept={r['kept']} dropped={r['dropped']}")
        return (f"LMOPS PACK — kept={r['kept']} dropped={r['dropped']} "
                f"~{r['approx_tokens']} tok\n{r['packed']}")
    if sub == "select":
        if "::" not in rest:
            return "❌ lmops select <query> :: ex1||ex2||ex3 [k]"
        q, exspec = rest.split("::", 1)
        bits = exspec.rsplit(maxsplit=1)
        k = 3
        exbody = exspec
        if len(bits) == 2 and bits[1].isdigit():
            k = int(bits[1])
            exbody = bits[0]
        examples = [e.strip() for e in re.split(r"\|\||\n", exbody)
                    if e.strip()]
        r = select_exemplars(q.strip(), examples, k=k)
        if not r.get("ok"):
            return f"❌ {r.get('error')}"
        _log_run("select", f"k={r['k']}")
        lines = [f"LMOPS SELECT — {r['k']} picked:"]
        for it in r["selected"]:
            lines.append(f"  [{it['index']}] score={it['score']} {it['text'][:120]}")
        return "\n".join(lines)
    if sub == "score":
        if "::" not in rest:
            return "❌ lmops score <name> :: candidate"
        name, cand = rest.split("::", 1)
        r = score_candidate(name.strip(), cand.strip())
        if not r.get("ok"):
            return f"❌ {r.get('error')}"
        _log_run("score", f"{name.strip()} score={r['score']}")
        return (f"LMOPS SCORE — {r['name']} score={r['score']} "
                f"promoted={r['promoted']} best={r['best_score']}")
    return f"❌ {_USAGE}"


# ---------------------------------------------------------------------------
# Tool bridge
# ---------------------------------------------------------------------------

def tool_lmops(op: str = "check", name: str = "", text: str = "",
               template: str = "", query: str = "", examples: str = "",
               vars: str = "", budget: int = 4000, k: int = 3,
               limit: int = 10) -> str:
    try:
        op = (op or "check").lower()
        if op == "check":
            return check_view()
        if op == "list":
            r = list_prompts()
            return json.dumps(r, ensure_ascii=False)
        if op == "history":
            try:
                return history_view(int(limit or 10))
            except Exception:
                return history_view(10)
        if op == "audit":
            try:
                return audit_view(int(limit or 20))
            except Exception:
                return audit_view(20)
        if op == "put":
            r = put_prompt(name or "prompt", template or text)
            if not r.get("ok"):
                return f"❌ {r.get('error')}"
            _log_run("put", name)
            return f"LMOPS PUT {r['name']} v{r['version']}"
        if op == "get":
            r = get_prompt(name)
            if not r.get("ok"):
                return f"❌ {r.get('error')}"
            v = r.get("version") or {}
            return str(v.get("template", ""))
        if op == "render":
            r = render_prompt(name, _parse_vars(vars))
            if not r.get("ok"):
                return f"❌ {r.get('error')}"
            return r["rendered"]
        if op == "pack":
            r = pack_structured(text, budget_chars=int(budget or 4000))
            if not r.get("ok"):
                return f"❌ {r.get('error')}"
            return r["packed"]
        if op == "select":
            ex = [e.strip() for e in re.split(r"\|\||\n", examples or "")
                  if e.strip()]
            r = select_exemplars(query or text, ex, k=int(k or 3))
            if not r.get("ok"):
                return f"❌ {r.get('error')}"
            return json.dumps(r["selected"], ensure_ascii=False)
        if op == "score":
            r = score_candidate(name or "prompt", template or text)
            if not r.get("ok"):
                return f"❌ {r.get('error')}"
            return (f"LMOPS SCORE {r['name']} score={r['score']} "
                    f"promoted={r['promoted']} best={r['best_score']}")
        return f"❌ {_USAGE}"
    except Exception as e:
        return f"❌ lmops error: {e}"


__all__ = [
    "VERSION", "SOURCE", "LICENSE",
    "set_scorer", "put_prompt", "get_prompt", "list_prompts",
    "render_prompt", "pack_structured", "select_exemplars",
    "score_candidate", "check_view", "history_view", "audit_view",
    "handle_lmops_command", "tool_lmops",
]
