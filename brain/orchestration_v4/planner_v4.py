# -*- coding: utf-8 -*-
"""OKTIMAS Planner v4 (Wave B) — goal -> routed multi-step plan -> budgeted run.

Planner v3 (tools/planner_v3.py) generic multi-step + retry engine tha.
v4 uske upar OKTIMAS-specific layer hai:

  * GOAL -> sub-goals (Roman Urdu "aur"/"phir" + English "and"/"then" split)
  * HAR sub-goal -> Tool Router se top-k candidates, best tool chosen
  * RISK: har step read / write / critical — read ke baghair approval nahi
  * BUDGET: max_steps, max_tokens (est), max_seconds — exceed ho to skip
  * VERIFY: har step ka "non_error" check
  * DRY-RUN default: kuch execute nahi hota jab tak `dry_run=False` na ho

Approval rule (AGENTS.md):
  * `risk == "read"` steps live run me chal sakte hain.
  * `risk == "write"` / `"critical"` steps sirf tab chalte hain jab caller
    `approve=True` de — warna step `needs_approval` mark hota hai
    (dry-run preview ke saath).
"""
from __future__ import annotations

import json
import re
import time
import uuid

from brain.orchestration_v4.tool_router import get_router

RISK_ORDER = {"read": 0, "write": 1, "critical": 2}

# "aur" / "and" / "phir" / "then" / ";" par multi-goal split
_SPLIT_RE = re.compile(
    r"\s*(?:;|\bthen\b|\bphir\b|\bke baad\b|\buske baad\b|\baur\b|\band\b)\s*",
    re.IGNORECASE,
)

STEP_TOKENS_EST = 180
STEP_SECONDS_EST = 10


def split_goal(goal: str, max_steps: int = 6) -> list[str]:
    """Goal ko sub-goals me todo (limit ke andar, khaali/mazedar parts hatao).

    "and"/"aur" par split sirf tab jab dono taraf 2+ words hon — warna
    "send email with subject and body" jaise phrase galat toot jate hain.
    """
    goal = (goal or "").strip()
    if not goal:
        return []
    raw = [p.strip(" ,.") for p in _SPLIT_RE.split(goal) if p.strip(" ,.")]
    raw = [p for p in raw if re.search(r"[A-Za-z0-9\u0600-\u06FF]", p)]
    parts: list[str] = []
    for p in raw:
        if parts and len(p.split()) < 2:
            parts[-1] = parts[-1] + " " + p  # single-word fragment wapas merge
        else:
            parts.append(p)
    parts = [p for p in parts if p.strip()]
    if len(parts) > max_steps:
        head = parts[: max_steps - 1]
        tail = " ".join(parts[max_steps - 1:])
        parts = head + [tail]
    return parts or [goal]


def _risk_within(risk: str, max_risk: str) -> bool:
    return RISK_ORDER.get(risk, 9) <= RISK_ORDER.get(max_risk, 0)


# ---------------------------------------------------------------------------
# Auto-arg extraction — goal se seedhe params (deterministic, no LLM).
# Sirf saaf patterns; shak ho to param bharta NAHI (fake args se tool fail
# hota hai — isliye "khaali chhodo" safe default hai).
# ---------------------------------------------------------------------------
_URL_RE = re.compile(r"https?://[^\s'\"<>]+")
_EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
_QUOTED_RE = re.compile(r'"([^"]{1,300})"|\'([^\']{1,300})\'|\u201c([^\u201d]{1,300})\u201d')
_PATH_RE = re.compile(r"((?:[A-Za-z]:\\|/|\./|\.\./)[^\s,'\"<>]+)")
_FENCED_RE = re.compile(r"```(?:[A-Za-z0-9_+-]+[ \t]*\n)?(.*?)```", re.DOTALL)
_CITY_PATTERNS = (
    re.compile(r"\bin\s+([A-Z][A-Za-z]+)"),
    re.compile(r"\b([A-Z][A-Za-z]+)\s+(?:ka|ki|ke|me|mein|se)\b"),
)

_URL_PARAMS = {"url", "link", "uri", "endpoint", "href"}
_EMAIL_PARAMS = {"to", "email", "recipient", "recipients", "addr", "address"}
_PATH_PARAMS = {"path", "file", "file_path", "filepath", "filename", "src", "source",
                "dir", "folder", "output", "out", "dest", "destination"}
_CODE_PARAMS = {"code", "script", "source_code", "snippet"}
_CITY_PARAMS = {"city", "location", "place", "town"}
_TEXT_PARAMS = {"text", "body", "content", "message", "question", "prompt",
                "query", "q", "term", "keyword", "title", "subject", "name"}


def _first_quoted(text: str) -> str:
    for m in _QUOTED_RE.finditer(text or ""):
        for g in m.groups():
            if g:
                return g.strip()
    return ""


def extract_params(goal: str, param_names: list[str]) -> dict:
    """Goal text se param_names me se jo saaf mile unhe bharo — warna khaali.

    Patterns:
      * URL           -> url/link/endpoint params
      * email address -> to/email/recipient params
      * path (C:\\.., /.., ./..) -> path/file/filename params
      * ```code```    -> code/script params
      * "quoted"      -> text/body/content/query/... params
      * "Karachi ka" / "in Karachi" -> city/location params
    """
    goal = goal or ""
    names = list(param_names or [])
    if not names:
        return {}
    out: dict = {}
    url = _URL_RE.search(goal)
    email = _EMAIL_RE.search(goal)
    path = _PATH_RE.search(goal)
    fenced = _FENCED_RE.search(goal)
    city = ""
    for rx in _CITY_PATTERNS:
        m = rx.search(goal)
        if m:
            city = m.group(1)
            break
    for name in names:
        key = str(name).strip().lower()
        if key in _URL_PARAMS and url:
            out[name] = url.group(0)
        elif key in _EMAIL_PARAMS and email:
            out[name] = email.group(0)
        elif key in _PATH_PARAMS and path:
            out[name] = path.group(1)
        elif key in _CODE_PARAMS and fenced:
            out[name] = fenced.group(1).strip()
        elif key in _CITY_PARAMS and city:
            out[name] = city
        elif key in _TEXT_PARAMS:
            quoted = _first_quoted(goal)
            if quoted:
                out[name] = quoted
    return out


def plan_goal(goal: str, max_steps: int = 6, top_k: int = 5,
              max_risk: str = "write", router=None) -> dict:
    """Goal se plan banao — kuch EXECUTE nahi hota. Deterministic (no LLM)."""
    router = router or get_router()
    subgoals = split_goal(goal, max_steps=max_steps)
    steps: list[dict] = []
    unresolved = 0
    for i, sg in enumerate(subgoals, 1):
        cands = router.search(sg, k=top_k)
        if not cands:
            unresolved += 1
            steps.append({
                "step": i, "goal": sg, "tool": None, "params": {},
                "param_names": [], "risk": None, "needs_approval": False,
                "candidates": [], "unresolved": True,
                "verify": {"type": "non_error"},
                "budget": {"tokens": 0, "seconds": 0},
            })
            continue
        best = cands[0]
        risk = best["risk"]
        params = extract_params(sg, best.get("params") or [])
        steps.append({
            "step": i,
            "goal": sg,
            "tool": best["tool"],
            "params": params,
            "param_names": best.get("params") or [],
            "risk": risk,
            "risk_allowed": _risk_within(risk, max_risk),
            "needs_approval": risk != "read",
            "candidates": cands,
            "unresolved": False,
            "verify": {"type": "non_error"},
            "budget": {"tokens": STEP_TOKENS_EST, "seconds": STEP_SECONDS_EST},
        })

    tokens_est = sum(s["budget"]["tokens"] for s in steps)
    seconds_est = sum(s["budget"]["seconds"] for s in steps)
    if not steps or unresolved == len(steps):
        status = "unplannable"
    elif unresolved:
        status = "partial"
    else:
        status = "ready"
    return {
        "plan_id": f"p4-{int(time.time())}-{uuid.uuid4().hex[:6]}",
        "goal": (goal or "").strip(),
        "created": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "planner": "v4",
        "steps": steps,
        "budget": {
            "max_steps": max_steps,
            "top_k": top_k,
            "max_risk": max_risk,
            "tokens_est": tokens_est,
            "seconds_est": seconds_est,
        },
        "status": status,
        "needs_approval": any(s["needs_approval"] for s in steps),
    }


def validate_plan(plan: dict, top_k: int | None = None) -> list[str]:
    """Plan ke structural contracts check karo — problems ki list."""
    issues: list[str] = []
    if not isinstance(plan, dict):
        return ["plan dict nahi hai"]
    if not (plan.get("goal") or "").strip():
        issues.append("goal khaali hai")
    steps = plan.get("steps")
    if not isinstance(steps, list) or not steps:
        return issues + ["steps khaali hain"]
    budget = plan.get("budget") or {}
    limit = top_k or budget.get("top_k") or 5
    if len(steps) > int(budget.get("max_steps") or len(steps)):
        issues.append("steps budget.max_steps se zyada hain")
    seen = set()
    for i, s in enumerate(steps, 1):
        if s.get("step") != i:
            issues.append(f"step index {s.get('step')} != {i}")
        if not s.get("goal"):
            issues.append(f"step {i}: goal khaali")
        cands = s.get("candidates") or []
        if len(cands) > limit:
            issues.append(f"step {i}: candidates {len(cands)} > top_k {limit}")
        if s.get("tool"):
            if s["tool"] in seen:
                issues.append(f"step {i}: duplicate tool {s['tool']}")
            seen.add(s["tool"])
            if s.get("risk") not in RISK_ORDER:
                issues.append(f"step {i}: risk invalid {s.get('risk')!r}")
            if s.get("needs_approval") != (s.get("risk") != "read"):
                issues.append(f"step {i}: needs_approval risk se match nahi karta")
        if not isinstance(s.get("verify"), dict) or s["verify"].get("type") != "non_error":
            issues.append(f"step {i}: verify contract missing")
        if not isinstance(s.get("params"), dict):
            issues.append(f"step {i}: params dict nahi hai")
    return issues


def _preview(value, limit: int = 400) -> str:
    try:
        if isinstance(value, str):
            text = value
        else:
            text = json.dumps(value, ensure_ascii=False, default=str)
    except Exception:  # noqa: BLE001
        text = repr(value)
    return text[:limit]


def execute_plan(plan: dict, tools: dict | None = None, approve: bool = False,
                 dry_run: bool = True, max_seconds: float | None = None,
                 retries: int = 1) -> dict:
    """Plan chalao. Default DRY-RUN. Write/critical ke liye approve=True lazmi."""
    steps = plan.get("steps") or []
    budget = plan.get("budget") or {}
    deadline = max_seconds if max_seconds is not None else budget.get("seconds_est", 60)

    if dry_run:
        return {
            "plan_id": plan.get("plan_id"),
            "status": "dry_run",
            "executed": 0,
            "needs_approval": bool(plan.get("needs_approval")),
            "steps": [{
                "step": s.get("step"), "goal": s.get("goal"),
                "would_call": s.get("tool"), "risk": s.get("risk"),
                "params": dict(s.get("params") or {}),
                "needs_approval": bool(s.get("needs_approval")),
            } for s in steps],
        }

    if tools is None:
        from brain.tool_registry import TOOLS  # lazy — heavy import
        tools = TOOLS

    t0 = time.time()
    out_steps: list[dict] = []
    completed = failed = skipped = approvals = 0
    for s in steps:
        tool = s.get("tool")
        if not tool:
            skipped += 1
            out_steps.append({"step": s.get("step"), "tool": None,
                              "status": "skipped_unresolved"})
            continue
        if time.time() - t0 > deadline:
            skipped += 1
            out_steps.append({"step": s.get("step"), "tool": tool,
                              "status": "skipped_budget"})
            continue
        risk = s.get("risk")
        if risk != "read" and not approve:
            approvals += 1
            out_steps.append({"step": s.get("step"), "tool": tool, "risk": risk,
                              "status": "needs_approval",
                              "params": dict(s.get("params") or {})})
            continue
        spec = tools.get(tool) if isinstance(tools, dict) else None
        func = spec.get("func") if isinstance(spec, dict) else None
        if not callable(func):
            failed += 1
            out_steps.append({"step": s.get("step"), "tool": tool,
                              "status": "failed", "error": "tool not callable / not found"})
            continue
        params = dict(s.get("params") or {})
        last_err = ""
        result = None
        ok = False
        attempts = 0
        for attempt in range(1 + max(0, int(retries))):
            attempts += 1
            try:
                result = func(**params)
                if isinstance(result, dict) and (result.get("error") or result.get("ok") is False):
                    last_err = str(result.get("error") or "tool returned error")
                    ok = False
                    break  # deterministic error — retry mat karo
                ok = True
                break
            except Exception as exc:  # noqa: BLE001
                last_err = f"{type(exc).__name__}: {exc}"[:200]
                ok = False
        if ok:
            completed += 1
            out_steps.append({"step": s.get("step"), "tool": tool, "status": "completed",
                              "attempts": attempts, "result": _preview(result)})
        else:
            failed += 1
            out_steps.append({"step": s.get("step"), "tool": tool, "status": "failed",
                              "attempts": attempts, "error": last_err})
    elapsed = round(time.time() - t0, 3)
    if approvals:
        status = "needs_approval"
    elif failed and completed:
        status = "partial"
    elif failed:
        status = "failed"
    elif skipped:
        status = "completed_with_skips"
    else:
        status = "completed"
    return {
        "plan_id": plan.get("plan_id"),
        "status": status,
        "executed": completed + failed,
        "completed": completed,
        "failed": failed,
        "skipped": skipped,
        "needs_approval": approvals,
        "elapsed_seconds": elapsed,
        "budget_seconds": deadline,
        "steps": out_steps,
    }


__all__ = ["split_goal", "plan_goal", "validate_plan", "execute_plan",
           "RISK_ORDER", "STEP_TOKENS_EST", "STEP_SECONDS_EST"]
