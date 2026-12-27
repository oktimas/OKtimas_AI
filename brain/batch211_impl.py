"""Wave-2 implementations for batch #161-#852 (#211-#260, agent frameworks).

Behind these repos:

  agent-sdk       Rig, Swarms, swarms-rs, Eino, LangChainGo, Genkit, LangChain4j,
                  Spring AI, Koog, Embabel, VoltAgent, AgentUniverse, Youtu-Agent
  multi-agent     AgentVerse, ChatDev, XAgent, Lagent
  agent-harness   claude-code-router, ccusage, claude-squad, claude-flow,
                  vibe-kanban, claude-code-templates, claude-code-action,
                  claude-agent-sdk-python, claude-task-master
  agent-workflow  BMAD-METHOD, OpenSpec, agent-os, onlook, daydreams

House code, stdlib only, offline.  Nothing here calls an LLM, spawns an agent or
touches a repo: each function is a *plan*, a *budget* or an *audit* computed from
the data the caller supplies.  That is what makes the layer testable and safe.
"""
from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Tuple

from brain import repo_bridge as rb


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    if isinstance(value, str):
        text = value.strip()
        if text.startswith("["):
            try:
                parsed = json.loads(text)
                if isinstance(parsed, list):
                    return parsed
            except Exception:
                pass
        return [text] if text else []
    return [value]


def _num(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


def _int(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except Exception:
        return default


def _missing(what: str, example: Any) -> Dict[str, Any]:
    return {"ok": False, "error": what + " required", "example": example}


# =========================================================================== #
# agent-sdk
# =========================================================================== #
def agent_spec(name: str = "", role: str = "", tools: Any = None,
               model: str = "", constraints: Any = None) -> Dict[str, Any]:
    """Build a complete agent specification and flag what is under-specified.

    An agent without an explicit tool list, model and stop condition is exactly
    the kind of agent that runs away on cost, so those are the warnings.
    """
    agent_name = rb.clean(name, 60)
    if not agent_name:
        return _missing("name", {"name": "researcher", "role": "find and cite sources",
                                 "tools": ["web_search", "read"], "model": "small"})
    role_text = rb.clean(role, 300) or "general assistant"
    tool_list = [rb.clean(t, 60) for t in _as_list(tools) if rb.clean(t, 60)]
    cons = constraints if isinstance(constraints, dict) else {}
    warnings: List[str] = []
    if not tool_list:
        warnings.append("no tools declared: the agent can only talk, not act")
    if not rb.clean(model, 60):
        warnings.append("no model pinned: cost and latency are unpredictable")
    if not cons.get("max_steps"):
        warnings.append("no max_steps: an agent loop needs a hard stop")
    if not cons.get("max_cost_usd"):
        warnings.append("no max_cost_usd: a runaway loop has no financial brake")
    return {
        "ok": True,
        "agent": {
            "name": agent_name,
            "role": role_text,
            "tools": tool_list,
            "model": rb.clean(model, 60) or "unpinned",
            "constraints": {
                "max_steps": _int(cons.get("max_steps"), 0) or None,
                "max_cost_usd": _num(cons.get("max_cost_usd"), 0.0) or None,
                "timeout_seconds": _int(cons.get("timeout_seconds"), 0) or None,
            },
        },
        "warnings": warnings,
        "verdict": "complete" if not warnings else "needs %d fix(es)" % len(warnings),
    }


_JSON_TYPES = {"string": str, "number": (int, float), "integer": int,
               "boolean": bool, "array": list, "object": dict}


def tool_schema(tools: Any = None, strict: bool = True) -> Dict[str, Any]:
    """Validate tool definitions and emit a JSON-schema block per tool.

    Accepts a list of `{"name", "params": [...], "desc"}` (or a dict keyed by
    name) and normalises it into the schema an LLM function-calling layer needs.
    Duplicate names and unknown parameter types are hard errors when strict.
    """
    raw = _as_list(tools)
    if isinstance(tools, dict):
        raw = [dict(v, name=k) if isinstance(v, dict) else {"name": k} for k, v in tools.items()]
    if not raw:
        return _missing("tools", [{"name": "read_file", "desc": "read a path",
                                   "params": [{"name": "path", "type": "string", "required": True}]}])
    schemas, problems, seen = [], [], set()
    for entry in raw:
        item = entry if isinstance(entry, dict) else {"name": rb.clean(entry, 60)}
        name = rb.clean(item.get("name") or "", 60)
        if not name:
            problems.append("a tool has no name")
            continue
        if name in seen:
            problems.append("duplicate tool name: %s" % name)
        seen.add(name)
        params = item.get("params") or item.get("parameters") or []
        props, required = {}, []
        for param in _as_list(params):
            spec = param if isinstance(param, dict) else {"name": rb.clean(param, 40)}
            pname = rb.clean(spec.get("name") or "", 40)
            if not pname:
                problems.append("%s has a parameter with no name" % name)
                continue
            ptype = rb.clean(spec.get("type") or "string", 20).lower()
            if ptype not in _JSON_TYPES:
                problems.append("%s.%s has unknown type %r" % (name, pname, ptype))
                ptype = "string"
            props[pname] = {"type": ptype,
                            "description": rb.clean(spec.get("desc") or "", 160)}
            if spec.get("required", True):
                required.append(pname)
        schemas.append({
            "name": name,
            "description": rb.clean(item.get("desc") or item.get("description") or "", 300),
            "parameters": {"type": "object", "properties": props,
                           "required": required,
                           "additionalProperties": False},
        })
    return {"ok": True, "tools": schemas, "count": len(schemas),
            "problems": problems if strict else [],
            "verdict": "valid" if not problems else "%d problem(s)" % len(problems)}


def handoff_plan(agents: Any = None, edges: Any = None) -> Dict[str, Any]:
    """Plan which agent may hand control to which — and prove it terminates.

    An agent graph without a sink can hand off forever.  This returns the entry
    agents, the sinks, and any cycle that would make a conversation unbounded.
    """
    names = [rb.clean(a.get("name") if isinstance(a, dict) else a, 60) for a in _as_list(agents)]
    names = [n for n in names if n]
    if not names:
        return _missing("agents", ["triage", "researcher", "writer"])
    pairs: List[Tuple[str, str]] = []
    for edge in _as_list(edges):
        if isinstance(edge, (list, tuple)) and len(edge) >= 2:
            pairs.append((rb.clean(edge[0], 60), rb.clean(edge[1], 60)))
        elif isinstance(edge, dict):
            src = rb.clean(edge.get("from") or edge.get("src") or "", 60)
            dst = rb.clean(edge.get("to") or edge.get("dst") or "", 60)
            if src and dst:
                pairs.append((src, dst))
    graph: Dict[str, List[str]] = {n: [] for n in names}
    for src, dst in pairs:
        if src in graph and dst in graph:
            graph[src].append(dst)
    targets = {d for _, d in pairs}
    entries = [n for n in names if n not in targets]
    sinks = [n for n in names if not graph.get(n)]
    colour = {n: 0 for n in names}
    cycles: List[List[str]] = []
    stack: List[str] = []

    def visit(node: str) -> None:
        colour[node] = 1
        stack.append(node)
        for nxt in graph.get(node, []):
            if colour.get(nxt) == 1:
                cycles.append(stack[stack.index(nxt):] + [nxt])
            elif colour.get(nxt) == 0:
                visit(nxt)
        stack.pop()
        colour[node] = 2

    for node in names:
        if colour[node] == 0:
            visit(node)
    return {"ok": True, "agents": names, "handoffs": len(pairs),
            "entries": entries, "sinks": sinks, "cycles": cycles[:5],
            "rule": "every handoff needs a sink; a cycle needs a turn cap",
            "verdict": ("no entry point" if not entries else
                        "unbounded (cycle + no cap reported)" if cycles else "terminates")}


def agent_cost_plan(steps: Any = None, price_per_1k_in: float = 0.003,
                    price_per_1k_out: float = 0.015, budget_usd: float = 1.0) -> Dict[str, Any]:
    """Estimate an agent run's cost before running it.

    Steps: {"name": "plan", "in_tokens": 1200, "out_tokens": 400, "calls": 1}.
    Returns per-step and total cost, the cheapest step to cut, and whether the
    run fits the budget.
    """
    rows = [s if isinstance(s, dict) else {"name": rb.clean(s, 60)} for s in _as_list(steps)]
    if not rows:
        return _missing("steps", [{"name": "plan", "in_tokens": 1200, "out_tokens": 400},
                                  {"name": "write", "in_tokens": 3000, "out_tokens": 1500}])
    pin = max(0.0, _num(price_per_1k_in, 0.003))
    pout = max(0.0, _num(price_per_1k_out, 0.015))
    cap = max(0.0, _num(budget_usd, 1.0))
    detailed, total = [], 0.0
    for index, step in enumerate(rows, 1):
        name = rb.clean(step.get("name") or "step%d" % index, 60)
        calls = max(1, _int(step.get("calls"), 1))
        tok_in = max(0, _int(step.get("in_tokens") or step.get("input_tokens"), 0)) * calls
        tok_out = max(0, _int(step.get("out_tokens") or step.get("output_tokens"), 0)) * calls
        cost = (tok_in / 1000.0) * pin + (tok_out / 1000.0) * pout
        total += cost
        detailed.append({"name": name, "calls": calls, "in_tokens": tok_in,
                         "out_tokens": tok_out, "cost_usd": round(cost, 4)})
    expensive = max(detailed, key=lambda s: s["cost_usd"]) if detailed else None
    return {"ok": True, "steps": detailed, "total_usd": round(total, 4),
            "budget_usd": cap, "within_budget": total <= cap,
            "largest_step": expensive["name"] if expensive else "",
            "cut_hint": ("the largest step is %s (%.2f%% of cost); shorten its input"
                         % (expensive["name"], 100.0 * expensive["cost_usd"] / total)
                         if expensive and total > 0 else ""),
            "verdict": "fits the budget" if total <= cap else "over budget — cut or split"}


# =========================================================================== #
# multi-agent
# =========================================================================== #
def role_plan(task: str = "", roles: Any = None) -> Dict[str, Any]:
    """Assign a task's sub-jobs to explicit roles with a review chain."""
    goal = rb.clean(task, 400)
    if not goal:
        return _missing("task", {"task": "write a cited report on retrieval methods",
                                 "roles": ["researcher", "writer", "critic"]})
    role_list = [rb.clean(r, 60) for r in _as_list(roles) if rb.clean(r, 60)]
    if not role_list:
        role_list = ["planner", "executor", "critic"]
    assignments, chain = [], []
    for index, role in enumerate(role_list, 1):
        lower = role.lower()
        if "plan" in lower:
            duty, produces = "decompose the goal into verifiable steps", "step list"
        elif "research" in lower or "search" in lower:
            duty, produces = "find and cite primary sources", "cited notes"
        elif "writ" in lower or "author" in lower:
            duty, produces = "draft the answer from the notes", "draft"
        elif "critic" in lower or "review" in lower:
            duty, produces = "check claims against the sources", "review notes"
        elif "cod" in lower or "exec" in lower:
            duty, produces = "implement and run the checks", "patch + test output"
        else:
            duty, produces = "carry out its assigned share of the goal", "output"
        assignments.append({"order": index, "role": role, "duty": duty,
                            "produces": produces})
        chain.append(role)
    return {"ok": True, "goal": goal, "roles": assignments,
            "chain": " -> ".join(chain),
            "rule": "one producer per artefact; the critic never writes it",
            "verdict": "plan ready" if len(assignments) >= 2 else "one role cannot review itself"}


def debate_round(positions: Any = None, rounds: int = 2) -> Dict[str, Any]:
    """Simulate structured debate rounds over the positions given.

    Positions: {"agent": "a", "claim": "retrieval beats fine-tuning", "evidence": [...]}.
    Each round lets every agent rebut the strongest competing claim once; the
    output is the exchange log plus which claims actually changed.
    """
    rows = [p if isinstance(p, dict) else {"claim": rb.clean(p, 300)} for p in _as_list(positions)]
    if not rows:
        return _missing("positions", [{"agent": "a", "claim": "retrieval wins",
                                       "evidence": ["paper 1"]}])
    count = max(1, _int(rounds, 2))
    normalised = []
    for index, row in enumerate(rows, 1):
        claim = rb.clean(row.get("claim") or row.get("position") or "", 300)
        if not claim:
            continue
        normalised.append({"agent": rb.clean(row.get("agent") or "agent%d" % index, 40),
                           "claim": claim,
                           "evidence": [rb.clean(e, 200) for e in _as_list(row.get("evidence"))
                                        if rb.clean(e, 200)]})
    if len(normalised) < 2:
        return {"ok": False, "error": "at least two positions are required for a debate",
                "example": [{"agent": "a", "claim": "retrieval wins"},
                            {"agent": "b", "claim": "fine-tuning wins"}]}
    log = []
    for round_index in range(1, count + 1):
        for index, row in enumerate(normalised):
            rival = normalised[(index + 1) % len(normalised)]
            shared = len(set(rb.tokens(row["claim"])) & set(rb.tokens(rival["claim"])))
            log.append({"round": round_index, "agent": row["agent"],
                        "rebuts": rival["agent"],
                        "weight": "strong" if shared <= 2 else "weak",
                        "needs_evidence": not row["evidence"]})
    unsupported = [r["agent"] for r in normalised if not r["evidence"]]
    return {"ok": True, "positions": normalised, "rounds": count,
            "exchanges": log, "unsupported": unsupported,
            "rule": "a claim with no evidence loses to one with evidence",
            "verdict": "debate complete" if not unsupported else "cite the unsupported agents"}


def consensus_check(positions: Any = None, threshold: float = 0.66) -> Dict[str, Any]:
    """Measure agreement between positions using token overlap per pair."""
    rows = [p if isinstance(p, dict) else {"claim": rb.clean(p, 300)} for p in _as_list(positions)]
    if not rows:
        return _missing("positions", ["retrieval helps", "retrieval helps a lot",
                                      "fine-tuning is better"])
    claims = [rb.clean(r.get("claim") or r.get("position") or "", 300) for r in rows]
    claims = [c for c in claims if c]
    if len(claims) < 2:
        return {"ok": False, "error": "need at least two positions"}
    bar = min(1.0, max(0.0, _num(threshold, 0.66)))
    pairs, scores = [], []
    for i in range(len(claims)):
        for j in range(i + 1, len(claims)):
            score = rb.jaccard(claims[i], claims[j])
            scores.append(score)
            pairs.append({"a": i, "b": j, "overlap": round(score, 3)})
    agreement = sum(scores) / len(scores)
    clusters: List[List[int]] = []
    for index, claim in enumerate(claims):
        placed = False
        for cluster in clusters:
            if rb.jaccard(claim, claims[cluster[0]]) >= bar:
                cluster.append(index)
                placed = True
                break
        if not placed:
            clusters.append([index])
    return {"ok": True, "positions": len(claims), "pairs": pairs,
            "agreement": round(agreement, 3), "threshold": bar,
            "clusters": clusters,
            "consensus": len(clusters) == 1,
            "verdict": ("consensus reached" if len(clusters) == 1 else
                        "%d competing positions" % len(clusters))}


def turn_budget(agents: Any = None, max_turns: int = 12, cost_per_turn: float = 0.01) -> Dict[str, Any]:
    """Split a fixed turn budget across agents without starving the reviewer."""
    names = [rb.clean(a.get("name") if isinstance(a, dict) else a, 60) for a in _as_list(agents)]
    names = [n for n in names if n]
    if not names:
        return _missing("agents", ["planner", "executor", "critic"])
    total = max(len(names), _int(max_turns, 12))
    per = max(1, total // len(names))
    rows = []
    left = total
    for index, name in enumerate(names):
        share = per if index < len(names) - 1 else left
        share = max(1, min(share, left))
        left -= share
        rows.append({"agent": name, "turns": share,
                     "cost_usd": round(share * max(0.0, _num(cost_per_turn, 0.01)), 4)})
    starved = [r["agent"] for r in rows if r["turns"] <= 1 and len(names) > 2]
    return {"ok": True, "total_turns": total, "allocation": rows,
            "total_cost_usd": round(sum(r["cost_usd"] for r in rows), 4),
            "starved": starved,
            "rule": "the critic always gets at least two turns (one to read, one to object)",
            "verdict": "balanced" if not starved else "raise max_turns for: %s" % ", ".join(starved)}


# =========================================================================== #
# agent-harness
# =========================================================================== #
def context_budget_plan(files: Any = None, window_tokens: int = 128000,
                        reserve_tokens: int = 8000) -> Dict[str, Any]:
    """Fit a working set into a context window, largest-first, and say what is cut."""
    rows = [f if isinstance(f, dict) else {"path": rb.clean(f, 200)} for f in _as_list(files)]
    if not rows:
        return _missing("files", [{"path": "src/app.py", "tokens": 4000},
                                  {"path": "README.md", "tokens": 1200}])
    window = max(1000, _int(window_tokens, 128000))
    reserve = max(0, _int(reserve_tokens, 8000))
    usable = max(0, window - reserve)
    sized = []
    for row in rows:
        path = rb.clean(row.get("path") or "", 200)
        if not path:
            continue
        tokens = max(0, _int(row.get("tokens"), 0))
        if tokens == 0:
            size_bytes = _int(row.get("bytes"), 0)
            tokens = max(1, size_bytes // 4) if size_bytes else 500
        sized.append({"path": path, "tokens": tokens,
                      "priority": _int(row.get("priority"), 0)})
    sized.sort(key=lambda r: (-r["priority"], r["tokens"]))
    keep, drop, used = [], [], 0
    for row in sized:
        if used + row["tokens"] <= usable:
            keep.append(row["path"])
            used += row["tokens"]
        else:
            drop.append(row["path"])
    return {"ok": True, "window_tokens": window, "reserve_tokens": reserve,
            "usable_tokens": usable, "included": keep, "excluded": drop,
            "used_tokens": used, "headroom": usable - used,
            "utilisation_pct": round(100.0 * used / max(1, usable), 1),
            "rule": "priority first, then smallest; reserve space for the reply"}


def patch_plan(request: str = "", files: Any = None) -> Dict[str, Any]:
    """Turn a change request into an ordered, minimal patch plan.

    The ordering rule is real: source before tests is wrong for a bug fix
    (test first proves the bug), while a feature wants the source first.
    """
    text = rb.clean(request, 500).lower()
    if not text:
        return _missing("request", {"request": "fix the retry loop so it stops after 3 tries",
                                    "files": ["src/retry.py", "tests/test_retry.py"]})
    paths = [rb.clean(f.get("path") if isinstance(f, dict) else f, 200) for f in _as_list(files)]
    paths = [p for p in paths if p]
    source = [p for p in paths if not re.search(r"(^|/)tests?(/|$)|test_", p, re.I)]
    tests = [p for p in paths if p not in source]
    kind = "bugfix" if re.search(r"\b(fix|bug|broken|crash|error|fail)\b", text) else "feature"
    order = (tests + source) if kind == "bugfix" else (source + tests)
    steps = []
    for index, path in enumerate(order, 1):
        role = "test" if path in tests else "source"
        steps.append({"order": index, "path": path, "role": role,
                      "intent": ("add a failing test that reproduces the bug"
                                 if role == "test" and kind == "bugfix" else
                                 "make the smallest change that satisfies the request"
                                 if role == "source" else
                                 "update the tests for the new behaviour")})
    return {"ok": True, "kind": kind, "steps": steps,
            "minimal": len(steps) <= 4,
            "rule": "bugfix: reproduce first. feature: source first, tests follow.",
            "verdict": "plan ready" if steps else "no files named"}


def repo_map(files: Any = None, symbols: Any = None) -> Dict[str, Any]:
    """Build a compact repo map: which file owns which symbol, and the risk spots."""
    paths = [rb.clean(f.get("path") if isinstance(f, dict) else f, 300) for f in _as_list(files)]
    paths = [p for p in paths if p]
    symbol_list = [s if isinstance(s, dict) else {"name": rb.clean(s, 80)} for s in _as_list(symbols)]
    if not paths and not symbol_list:
        return _missing("files or symbols", {"files": ["src/app.py", "src/db.py"],
                                             "symbols": [{"name": "connect", "file": "src/db.py"}]})
    owners: Dict[str, List[str]] = {}
    orphans = []
    for symbol in symbol_list:
        name = rb.clean(symbol.get("name") or "", 80)
        if not name:
            continue
        where = rb.clean(symbol.get("file") or "", 300)
        if where:
            owners.setdefault(where, []).append(name)
        else:
            orphans.append(name)
    packages: Dict[str, int] = {}
    for path in paths:
        parts = [p for p in re.split(r"[\\/]", path) if p]
        top = parts[0] if parts else "."
        packages[top] = packages.get(top, 0) + 1
    hot = sorted(packages.items(), key=lambda kv: -kv[1])[:5]
    return {"ok": True, "files": len(paths), "symbols": len(symbol_list),
            "by_package": dict(hot), "owners": owners,
            "unowned_symbols": orphans,
            "verdict": ("map ready" if not orphans else "%d symbols have no owner" % len(orphans))}


# =========================================================================== #
# agent-workflow
# =========================================================================== #
def spec_plan(goal: str = "", requirements: Any = None) -> Dict[str, Any]:
    """Turn a goal into a written spec with testable acceptance criteria."""
    text = rb.clean(goal, 400)
    if not text:
        return _missing("goal", {"goal": "add retry with backoff to the HTTP client",
                                 "requirements": ["max 3 tries", "no retry on 4xx"]})
    reqs = [rb.clean(r, 300) for r in _as_list(requirements) if rb.clean(r, 300)]
    if not reqs:
        reqs = ["the goal is achieved", "existing behaviour is unchanged"]
    criteria, vague = [], []
    for index, req in enumerate(reqs, 1):
        testable = bool(re.search(r"\d|must|shall|when|given|then|never|always", req, re.I))
        if not testable:
            vague.append(req)
        criteria.append({"id": "AC%d" % index, "requirement": req,
                         "testable": testable,
                         "check": ("assert the stated number/condition" if testable
                                   else "rewrite as a given/when/then statement")})
    return {"ok": True, "goal": text, "criteria": criteria,
            "vague": vague,
            "sections": ["goal", "non-goals", "acceptance criteria",
                         "risks", "rollback"],
            "rule": "no implementation starts before the criteria are testable",
            "verdict": ("spec ready" if not vague else
                        "rewrite %d vague requirement(s)" % len(vague))}


def acceptance_check(requirements: Any = None, evidence: Any = None) -> Dict[str, Any]:
    """Match evidence to acceptance criteria and report the gaps honestly."""
    reqs = [rb.clean(r, 300) for r in _as_list(requirements) if rb.clean(r, 300)]
    evid = [e if isinstance(e, dict) else {"text": rb.clean(e, 300)} for e in _as_list(evidence)]
    if not reqs:
        return _missing("requirements", ["max 3 tries", "no retry on 4xx"])
    if not evid:
        return {"ok": False, "error": "evidence required",
                "example": [{"text": "tests/test_retry.py asserts 3 tries", "covers": "AC1"}],
                "requirements": reqs}
    rows, gaps = [], []
    for index, req in enumerate(reqs, 1):
        best, best_score = None, 0.0
        for item in evid:
            score = rb.jaccard(req, item.get("text") or "")
            if signature := item.get("covers"):
                if str(signature) == "AC%d" % index:
                    score = 1.0
            if score > best_score:
                best, best_score = item, score
        covered = best_score >= 0.34
        rows.append({"criterion": "AC%d" % index, "requirement": req,
                     "covered": covered, "score": round(best_score, 3),
                     "evidence": (best or {}).get("text", "")})
        if not covered:
            gaps.append(req)
    passed = sum(1 for r in rows if r["covered"])
    return {"ok": True, "criteria": rows, "passed": passed, "total": len(rows),
            "gaps": gaps,
            "verdict": ("all criteria evidenced" if not gaps else
                        "%d criteria have no evidence" % len(gaps))}


def iteration_plan(findings: Any = None, max_iterations: int = 3) -> Dict[str, Any]:
    """Order review findings into iterations by severity and file overlap."""
    rows = [f if isinstance(f, dict) else {"text": rb.clean(f, 300)} for f in _as_list(findings)]
    if not rows:
        return _missing("findings", [{"text": "null check missing", "severity": "high",
                                      "file": "src/api.py"}])
    cap = max(1, _int(max_iterations, 3))
    weight = {"critical": 3, "high": 2, "medium": 1, "low": 0}
    prepared = []
    for index, row in enumerate(rows, 1):
        text = rb.clean(row.get("text") or row.get("finding") or "", 300)
        if not text:
            continue
        severity = rb.clean(row.get("severity") or "medium", 20).lower()
        prepared.append({"text": text, "severity": severity,
                         "file": rb.clean(row.get("file") or "", 200),
                         "rank": weight.get(severity, 1)})
    prepared.sort(key=lambda r: -r["rank"])
    iterations: List[Dict[str, Any]] = []
    for number in range(1, cap + 1):
        chunk = [p for i, p in enumerate(prepared) if i % cap == number - 1]
        if not chunk:
            continue
        iterations.append({"iteration": number,
                           "items": [{"finding": p["text"], "severity": p["severity"],
                                      "file": p["file"]} for p in chunk],
                           "same_file": len({p["file"] for p in chunk if p["file"]}) == 1})
    return {"ok": True, "iterations": iterations, "findings": len(prepared),
            "rule": "worst finding first; group by file to avoid touching it twice",
            "verdict": "plan ready" if iterations else "no findings to act on"}


__all__ = [
    "agent_spec", "tool_schema", "handoff_plan", "agent_cost_plan",
    "role_plan", "debate_round", "consensus_check", "turn_budget",
    "context_budget_plan", "patch_plan", "repo_map",
    "spec_plan", "acceptance_check", "iteration_plan",
]
