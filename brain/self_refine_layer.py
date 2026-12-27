"""Self-Refine Layer v1.0 — brain/self_refine_layer.py

Feature adopted: madaan/self-refine (**Apache-2.0** — house-impl, upstream
code copied nahi; idea + task-shape adopt kiya gaya, is file ka poora code
OKTIMAS ka apna hai). Paper: "Self-Refine: Iterative Refinement with
Self-Feedback" (Madaan et al., 2303.17651).

Self-Refine ka core loop — LLM apne output par **feedback** generate karta
hai, feedback se output **improve** karta hai, aur ye **iteratively** repeat
karta hai jab tak stopping criteria na mil jaye:

    Init (initial output) -> Feedback (self-critique, scored) ->
    Iterate (refine) -> [stopping criteria not met] -> Feedback ...

Upstream LLM-heavy stack (prompt-lib + OpenAI) ki jagah **stdlib-only
house port** — offline, zero API key, pura local, deterministic:

  * 5-criterion scored feedback (clarity / completeness / structure /
    concision / correctness) — 1..5 per criterion, 25 total, jaise
    upstream ke `SCORES` blocks (total score /25)
  * task profiles: general | acronym | code | summary (upstream ke
    acronym / readability / commongen tasks ke shape mein)
  * deterministic refine operators: whitespace + filler cleanup, repeated
    sentence/phrase dedupe, sentence casing + terminal punctuation,
    keyword-coverage boost (summary), readability cleanup (code)
  * stopping criteria: score >= threshold (default 22/25) ya
    refinement se koi change na ho (convergence) ya max-iterations
  * optional LLM hook — `set_llm(fn)` se asli LLM feedback/refine lagaya
    ja sakta hai; default offline heuristics
  * run history (brain/data/self_refine_state.json) + redacted
    super_guard.AuditLog reuse

Commands (via handle_selfrefine_command, `selfrefine ...`):
    selfrefine check
    selfrefine run <text> [task] [max_iter]
    selfrefine feedback <text> [task]        # sirf feedback step
    selfrefine refine <text> [task]          # sirf ek refine step
    selfrefine tasks
    selfrefine history [n]
    selfrefine audit [n]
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
SOURCE = "https://github.com/madaan/self-refine"
LICENSE = "Apache-2.0"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "self_refine_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "self_refine_audit.jsonl"

MAX_TEXT = 100_000
MAX_ITER_DEFAULT = 5
MAX_ITER_CAP = 10
STOP_SCORE_DEFAULT = 22          # 25 mein se — upstream jaisa high bar
MAX_RUNS = 500

TASKS = ("general", "acronym", "code", "summary")

_CRITERIA = ("clarity", "completeness", "structure", "concision",
             "correctness")

_USAGE = ("selfrefine: check | run <text> [task] [max_iter] | "
          "feedback <text> [task] | refine <text> [task] | tasks | "
          "history [n] | audit [n]")

# Deterministic filler cues (upstream feedback prompt mein LLM karta hai;
# hum offline heuristics se wahi shape produce karte hain).
_FILLERS = re.compile(
    r"\b(?:very|really|basically|actually|just|simply|literally|"
    r"totally|absolutely|quite|rather|kind of|sort of|in order to)\b",
    re.I,
)
_MULTI_SPACE = re.compile(r"[ \t]{2,}")
_REPEAT_WORD = re.compile(r"\b(\w+)(?:\s+\1\b)+", re.I)
_MISSING_PUNCT = re.compile(r"[^.!?:\n\r]\s*$")

_LLM: Optional[Callable[[str], str]] = None


def set_llm(fn: Optional[Callable[[str, str], str]]) -> None:
    """Optional LLM hook: fn(task, prompt) -> str. None = offline mode."""
    global _LLM
    _LLM = fn


def state_path() -> Path:
    return Path(os.environ.get("OKTIMAS_SELFREFINE_STATE")
                or _STATE_DEFAULT)


def audit_path() -> Path:
    return Path(os.environ.get("OKTIMAS_SELFREFINE_AUDIT")
                or _AUDIT_DEFAULT)


def _audit(op: str, args: Dict[str, Any], detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), "hassan").record(
            "selfrefine", {"op": op, **args},
            decision="allow", status="ok", risk="low",
            detail=detail, mode="offline")
    except Exception:
        pass  # audit best-effort — layer ko kabhi nahi girata


def _load() -> Dict[str, Any]:
    p = state_path()
    if p.exists():
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(data, dict) and "runs" in data:
                return data
        except Exception:
            pass
    return {"runs": []}


def _save(s: Dict[str, Any]) -> None:
    s["runs"] = s["runs"][-MAX_RUNS:]
    p = state_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(s, indent=2, ensure_ascii=False),
                 encoding="utf-8")


# ---------------------------------------------------------------------------
# Step 1 — INIT: initial output
# ---------------------------------------------------------------------------

def _tokens(text: str) -> List[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def generate_initial(task: str, inp: str) -> str:
    """Upstream `Init` prompt ka offline counterpart — pehla draft."""
    inp = (inp or "").strip()
    if task == "acronym":
        words = [w for w in re.findall(r"[A-Za-z][A-Za-z0-9+-]*", inp)
                 if len(w) > 2][:6]
        if not words:
            return inp.upper()[:8] or "OK"
        return "".join(w[0].upper() for w in words)
    if task == "summary":
        sents = re.split(r"(?<=[.!?])\s+|\n+", inp)
        sents = [s.strip() for s in sents if s.strip()]
        return " ".join(sents[:2]) if sents else inp[:300]
    if task == "code":
        return inp
    return inp


# ---------------------------------------------------------------------------
# Step 2 — FEEDBACK: scored self-critique (upstream SCORES shape)
# ---------------------------------------------------------------------------

def _score_clarity(text: str) -> Tuple[int, str]:
    fillers = len(_FILLERS.findall(text))
    long_words = [w for w in _tokens(text) if len(w) > 14]
    if fillers == 0 and not long_words:
        return 5, "saaf aur direct — filler nahi, shabd chhote"
    if fillers <= 2:
        return 4, f"{fillers} filler word(s) — halki safai ho sakti hai"
    return 2, f"{fillers} filler words — bohot saara clutter hatao"


def _score_completeness(text: str, task: str, inp: str) -> Tuple[int, str]:
    if not text.strip():
        return 1, "khali output"
    if task == "summary" and inp:
        cov = len(set(_tokens(inp)) & set(_tokens(text)))
        base = max(1, len(set(_tokens(inp))))
        ratio = cov / base
        if ratio >= 0.5:
            return 5, f"input keywords ka {ratio:.0%} cover ho raha hai"
        if ratio >= 0.25:
            return 3, f"sirf {ratio:.0%} keyword coverage — aur detail chahiye"
        return 2, f"keyword coverage {ratio:.0%} — input ki key points miss"
    if len(text) < 20:
        return 2, "bohot chhota — zyada substance do"
    if len(text) < 60:
        return 4, "theek hai, thoda aur detail behtar"
    return 5, "content sufficient hai"


def _score_structure(text: str) -> Tuple[int, str]:
    paras = [p for p in text.split("\n") if p.strip()]
    sents = re.split(r"(?<=[.!?])\s+", text.strip())
    sents = [s for s in sents if s.strip()]
    if len(paras) >= 2 and len(sents) >= 3:
        return 5, "paragraph + sentences ka structure clear hai"
    if len(sents) >= 2:
        return 4, "sentences hain, paragraph break behtar hoga"
    if len(sents) == 1 and len(text) > 120:
        return 2, "ek hi lamba run-on sentence — tod do"
    return 3, "structure basic hai"


def _score_concision(text: str) -> Tuple[int, str]:
    words = _tokens(text)
    if not words:
        return 1, "kuch nahi hai"
    dupes = len(_REPEAT_WORD.findall(text))
    sent_lens = [len(_tokens(s))
                 for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    avg = (sum(sent_lens) / len(sent_lens)) if sent_lens else len(words)
    if dupes == 0 and avg <= 25:
        return 5, "tight aur concise — repetition nahi"
    if dupes <= 1 and avg <= 35:
        return 4, "mostly concise, thoda aur chhota ho sakta hai"
    if dupes >= 3:
        return 2, f"{dupes} repeated word-run(s) — duplicate hatao"
    return 3, "lambai theek hai, thodi trimming behtar"


def _score_correctness(text: str) -> Tuple[int, str]:
    issues = []
    if _MULTI_SPACE.search(text):
        issues.append("double spaces")
    if _REPEAT_WORD.search(text):
        issues.append("repeated words")
    body = text.strip()
    if body and not body.endswith((".", "!", "?", ":", "}", ")", "]",
                                  "`", '"', "'")):
        issues.append("terminal punctuation missing")
    if re.search(r"[a-z]\.[A-Z]", text):
        issues.append("sentence spacing missing")
    if not issues:
        return 5, "formatting theek — koi mechanical issue nahi"
    if len(issues) <= 2:
        return 4, ", ".join(issues)
    return 2, ", ".join(issues)


def generate_feedback(task: str, output: str, inp: str = "") -> Dict[str, Any]:
    """Upstream `Feedback` prompt ka offline counterpart — scored critique."""
    if _LLM is not None:
        try:
            raw = _LLM(task, "FEEDBACK:\n" + output)
            if raw and raw.strip():
                return {"ok": True, "source": "llm",
                        "text": raw.strip()[:4000]}
        except Exception:
            pass  # LLM fail ho to offline feedback se aage badho
    scores: Dict[str, Dict[str, Any]] = {}
    scores["clarity"] = dict(zip(("score", "note"),
                                 _score_clarity(output)))
    scores["completeness"] = dict(
        zip(("score", "note"), _score_completeness(output, task, inp)))
    scores["structure"] = dict(zip(("score", "note"),
                                   _score_structure(output)))
    scores["concision"] = dict(zip(("score", "note"),
                                   _score_concision(output)))
    scores["correctness"] = dict(zip(("score", "note"),
                                     _score_correctness(output)))
    total = sum(int(v["score"]) for v in scores.values())
    lines = [f"* {k}: {v['note']} ({v['score']}/5)"
             for k, v in scores.items()]
    lines.append(f"* Total score: {total}/25")
    return {"ok": True, "source": "offline", "scores": scores,
            "total": total, "text": "\n".join(lines)}


# ---------------------------------------------------------------------------
# Step 3 — ITERATE: feedback-driven refinement
# ---------------------------------------------------------------------------

def _refine_text(task: str, text: str, fb: Dict[str, Any],
                 inp: str = "") -> str:
    """Refine operators — sirf wahi badlaav jo feedback ne maange."""
    out = text
    # mechanical cleanup (correctness feedback)
    out = _MULTI_SPACE.sub(" ", out)
    out = _REPEAT_WORD.sub(r"\1", out)
    # filler removal (clarity feedback)
    total = int(fb.get("total") or 0)
    scores = fb.get("scores") or {}
    if int((scores.get("clarity") or {}).get("score", 5)) <= 3:
        out = _FILLERS.sub("", out)
        out = _MULTI_SPACE.sub(" ", out)
        out = re.sub(r"\s+([,.;:])", r"\1", out)
    # repeated-sentence dedupe (structure/concision feedback)
    sents = re.split(r"(?<=[.!?])\s+", out.strip())
    seen, kept = set(), []
    for s in sents:
        key = re.sub(r"\W+", "", s.lower())[:80]
        if key and key in seen:
            continue
        seen.add(key)
        kept.append(s)
    out = " ".join(x for x in kept if x)
    # casing + terminal punctuation (correctness)
    if out:
        out = out[0].upper() + out[1:]
        if _MISSING_PUNCT.search(out) and not out.endswith((":", "\n")):
            out += "."
    # task-specific
    if task == "summary" and inp:
        cov = len(set(_tokens(inp)) & set(_tokens(out)))
        if cov / max(1, len(set(_tokens(inp)))) < 0.4:
            sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", inp)
                     if s.strip()]
            boost = " ".join(sents[:2]).strip()
            if boost and boost.lower() not in out.lower():
                out = (out + " " + boost).strip()
    if task == "code":
        out = re.sub(r"\n{3,}", "\n\n", out)
    # convergence guard: kuch na badla ho to wapas (loop break)
    return out if out.strip() else text


def refine_once(task: str, output: str, fb: Optional[Dict[str, Any]] = None,
                inp: str = "") -> Dict[str, Any]:
    """Ek `Iterate` step — feedback lagakar naya output."""
    if fb is None:
        fb = generate_feedback(task, output, inp)
    if _LLM is not None:
        try:
            raw = _LLM(task, "REFINE:\n" + output + "\nFEEDBACK:\n"
                       + str(fb.get("text", "")))
            if raw and raw.strip() and raw.strip() != output.strip():
                return {"ok": True, "source": "llm",
                        "output": raw.strip()[:MAX_TEXT]}
        except Exception:
            pass
    new = _refine_text(task, output, fb, inp)
    return {"ok": True, "source": "offline", "output": new}


# ---------------------------------------------------------------------------
# Full loop: Init -> Feedback -> Iterate -> stopping criteria
# ---------------------------------------------------------------------------

def self_refine(text: str, task: str = "general",
                max_iter: int = MAX_ITER_DEFAULT,
                stop_score: int = STOP_SCORE_DEFAULT,
                keep_history: bool = True) -> Dict[str, Any]:
    """Poora Self-Refine loop — stopping criteria tak iteratively refine."""
    task = task if task in TASKS else "general"
    try:
        max_iter = max(1, min(int(max_iter), MAX_ITER_CAP))
    except Exception:
        max_iter = MAX_ITER_DEFAULT
    inp = (text or "").strip()[:MAX_TEXT]
    if not inp:
        return {"ok": False, "error": "text required",
                "usage": _USAGE}
    current = generate_initial(task, inp)
    trace: List[Dict[str, Any]] = []
    stopped = "max_iterations"
    for it in range(max_iter):
        fb = generate_feedback(task, current, inp)
        total = int(fb.get("total") or 0)
        trace.append({"iter": it, "score": total,
                      "feedback": fb.get("text", ""),
                      "output": current})
        if total >= stop_score:
            stopped = "score_met"
            break
        step = refine_once(task, current, fb, inp)
        new = step.get("output", current)
        if new == current:
            stopped = "converged"
            break
        current = new
    else:
        fb = generate_feedback(task, current, inp)
        trace.append({"iter": max_iter, "score": int(fb.get("total") or 0),
                      "feedback": fb.get("text", ""), "output": current})
    final_fb = trace[-1]
    result = {
        "ok": True,
        "task": task,
        "iterations": len(trace),
        "stopped": stopped,
        "final_score": final_fb["score"],
        "output": current,
        "trace": trace,
        "source": LICENSE,
    }
    if keep_history:
        s = _load()
        s["runs"].append({
            "id": uuid.uuid4().hex[:8],
            "ts": time.time(),
            "task": task,
            "input": inp[:500],
            "iterations": len(trace),
            "stopped": stopped,
            "final_score": final_fb["score"],
            "output_chars": len(current),
        })
        _save(s)
        _audit("run", {"task": task, "iters": len(trace),
                       "score": final_fb["score"],
                       "stopped": stopped},
               detail=f"self-refine loop {stopped}")
    return result


# ---------------------------------------------------------------------------
# Views + commands
# ---------------------------------------------------------------------------

def check_view() -> str:
    s = _load()
    return (f"SELF-REFINE LAYER v{VERSION} — {SOURCE} ({LICENSE}) | "
            f"runs={len(s['runs'])} | llm={'on' if _LLM else 'offline'} | "
            f"tasks={','.join(TASKS)} | stop_score={STOP_SCORE_DEFAULT}/25")


def history_view(n: int = 10) -> str:
    s = _load()
    rows = s["runs"][-n:]
    if not rows:
        return "SELF-REFINE history khali hai."
    lines = ["SELF-REFINE history (latest first):"]
    for r in reversed(rows):
        ts = time.strftime("%Y-%m-%d %H:%M", time.localtime(r["ts"]))
        lines.append(
            f"  {r['id']} {ts} [{r['task']}] "
            f"iters={r['iterations']} score={r['final_score']}/25 "
            f"({r['stopped']})")
    return "\n".join(lines)


def audit_view(n: int = 20) -> str:
    try:
        from brain.super_guard import AuditLog
        rows = AuditLog(audit_path(), "hassan").tail(n)
    except Exception as e:
        return f"❌ audit error: {e}"
    if not rows:
        return "SELF-REFINE audit khali hai."
    return "\n".join(
        f"{r.get('ts_utc','')} {r.get('tool','')} "
        f"{r.get('arguments',{}).get('op','')} {r.get('status','')}"
        for r in rows)


def handle_selfrefine_command(text: str, raw: str = "") -> Optional[str]:
    """master_brain route: `selfrefine ...` (nahi mila to None)."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or not re.match(r"^self[_-]?refine$", parts[0].lower()):
        return None
    sub = parts[1].lower() if len(parts) > 1 else "check"
    rest = parts[2] if len(parts) > 2 else ""
    if sub == "check":
        return check_view()
    if sub == "tasks":
        return ("SELF-REFINE tasks: " + " | ".join(TASKS) +
                "\nrun: selfrefine run <text> [task] [max_iter]")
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
    if sub in ("run", "feedback", "refine"):
        if not rest.strip():
            return (f"❌ selfrefine {sub} <text> [task] [max_iter] — "
                    f"text chahiye")
        body, task, max_iter = rest.strip(), "general", MAX_ITER_DEFAULT
        # trailing tokens parse karo: pehle int (max_iter), phir task name;
        # bacha hua poora string = text (spaces ke sath).
        toks = body.rsplit()
        if len(toks) > 1 and toks[-1].isdigit():
            max_iter = max(1, min(int(toks[-1]), MAX_ITER_CAP))
            toks = toks[:-1]
        if len(toks) > 1 and toks[-1].lower() in TASKS:
            task = toks[-1].lower()
            toks = toks[:-1]
        body = " ".join(toks)
        if not body:
            return (f"❌ selfrefine {sub} <text> [task] [max_iter] — "
                    f"text chahiye")
        if sub == "feedback":
            fb = generate_feedback(task, body)
            return f"SELF-REFINE FEEDBACK [{task}]\n{fb['text']}"
        if sub == "refine":
            fb = generate_feedback(task, body)
            step = refine_once(task, body, fb)
            return (f"SELF-REFINE REFINE [{task}] score "
                    f"{fb.get('total','?')}/25\n{step['output']}")
        r = self_refine(body, task, max_iter=max_iter)
        if not r.get("ok"):
            return f"❌ {r.get('error', 'refine failed')}"
        return (f"SELF-REFINE RUN [{r['task']}] — {r['iterations']} "
                f"iter, stopped={r['stopped']}, "
                f"score={r['final_score']}/25\n\n{r['output']}")
    return f"❌ {_USAGE}"


# ---------------------------------------------------------------------------
# Tool bridge (tool_registry ke liye) — hamesha string, kabhi raise nahi
# ---------------------------------------------------------------------------

def tool_self_refine(op: str = "check", text: str = "",
                     task: str = "general", max_iter: int = 3,
                     limit: int = 10) -> str:
    try:
        op = (op or "check").lower()
        if op == "check":
            return check_view()
        if op == "tasks":
            return ("SELF-REFINE tasks: " + " | ".join(TASKS))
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
        if op == "feedback":
            if not text:
                return "❌ feedback needs text"
            fb = generate_feedback(task if task in TASKS else "general", text)
            return f"SELF-REFINE FEEDBACK\n{fb['text']}"
        if op == "refine":
            if not text:
                return "❌ refine needs text"
            tk = task if task in TASKS else "general"
            fb = generate_feedback(tk, text)
            step = refine_once(tk, text, fb)
            return (f"SELF-REFINE REFINE [{tk}] "
                    f"{fb.get('total','?')}/25\n{step['output']}")
        if op == "run":
            if not text:
                return "❌ run needs text"
            r = self_refine(text, task if task in TASKS else "general",
                            max_iter=max_iter)
            if not r.get("ok"):
                return f"❌ {r.get('error', 'failed')}"
            return (f"SELF-REFINE RUN [{r['task']}] {r['iterations']} "
                    f"iter, {r['stopped']}, score={r['final_score']}/25\n"
                    f"\n{r['output']}")
        return f"❌ {_USAGE}"
    except Exception as e:
        return f"❌ selfrefine error: {e}"


__all__ = [
    "VERSION", "SOURCE", "LICENSE", "TASKS",
    "set_llm", "generate_initial", "generate_feedback", "refine_once",
    "self_refine", "check_view", "history_view", "audit_view",
    "handle_selfrefine_command", "tool_self_refine",
]
