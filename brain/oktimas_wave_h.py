"""OKTIMAS Wave H native adapters for repositories 101-120.

Clean-room native tools + honest optional upstream bridges.  No upstream source
is copied; no fake package availability; no external network or command execution
without explicit confirmation; no secrets are read or logged.
"""
from __future__ import annotations

import importlib.util
import json
import math
import random
import re
import shlex
import shutil
import subprocess
from collections import deque
from dataclasses import asdict
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence

from brain.wave_h_101_120 import (
    BY_NUMBER,
    BY_TOOL_KEY,
    REPOSITORIES,
    SOURCE,
    TOOL_KEYS,
    RepoProfile,
    tool_key,
)

# ---------------------------------------------------------------------------
# Discovery / honest status
# ---------------------------------------------------------------------------

def _package_status(package: Optional[str]) -> Dict[str, Any]:
    if not package:
        return {"package": None, "installed": None, "meaning": "no upstream Python package required"}
    try:
        spec = importlib.util.find_spec(package)
    except Exception:
        spec = None
    return {
        "package": package,
        "installed": spec is not None,
        "meaning": "importable package present" if spec is not None else "optional package not installed; native OKTIMAS mapping may still work",
    }


def _which(cmd: str) -> Optional[str]:
    try:
        return shutil.which(cmd)
    except Exception:
        return None


def _profile_for(key: str) -> Optional[RepoProfile]:
    key = (key or "").strip()
    if key in BY_TOOL_KEY:
        return BY_TOOL_KEY[key]
    lowered = key.casefold()
    for repo in REPOSITORIES:
        if lowered in {repo.name.casefold(), str(repo.number), tool_key(repo)}:
            return repo
    return None


def list_repos() -> Dict[str, Any]:
    return {
        "ok": True,
        "source": SOURCE,
        "count": len(REPOSITORIES),
        "repositories": [asdict(r) for r in REPOSITORIES],
        "tool_keys": TOOL_KEYS,
    }


def status(key: Optional[str] = None) -> Dict[str, Any]:
    selected = REPOSITORIES if not key else ([_profile_for(key)] if _profile_for(key) else [])
    if key and not selected:
        return {"ok": False, "error": "unknown Wave H repo key/number/name", "key": key, "tool_keys": TOOL_KEYS}
    rows: List[Dict[str, Any]] = []
    for repo in selected:
        rows.append({
            **asdict(repo),
            "tool_key": tool_key(repo),
            "sequential": True,
            "source": SOURCE,
            "native_or_optional_status": _package_status(repo.upstream_python_package),
            "upstream_code_vendored": False,
            "full_upstream_verified": False,
            "license_verified": repo.license != "pending-verification",
            "license_requires_recheck": repo.license == "pending-verification",
            "safety": {
                "no_code_copy": repo.no_code_copy,
                "external_network_requires_approval": True,
                "external_send_requires_approval": True,
                "external_command_requires_confirm": True,
                "secrets_must_not_be_logged": True,
                "tier2_tier3_requires_approval": True,
            },
        })
    return {
        "ok": True,
        "count": len(rows),
        "repositories": rows,
        "note": "Native adapters are real clean-room OKTIMAS code. Full upstream software is optional; no full upstream verification or vendoring is claimed.",
    }


def doctor(key: Optional[str] = None) -> Dict[str, Any]:
    selected = REPOSITORIES if not key else ([_profile_for(key)] if _profile_for(key) else [])
    checks: List[Dict[str, Any]] = []
    for repo in selected:
        pkg = _package_status(repo.upstream_python_package)
        cli_names: List[str] = []
        if repo.number == 107:
            cli_names = ["downward", "fast-downward", "fast_downward"]
        elif repo.number == 108:
            cli_names = ["pyperplan"]
        elif repo.number == 116:
            cli_names = ["minizinc"]
        elif repo.number == 118:
            cli_names = ["clingo"]
        elif repo.number == 119:
            cli_names = ["cvc5"]
        elif repo.number == 109:
            cli_names = ["julia"]
        checks.append({
            "number": repo.number,
            "name": repo.name,
            "tool_key": tool_key(repo),
            "native_ok": True,
            "optional_python": pkg,
            "optional_cli": {name: bool(_which(name)) for name in cli_names},
            "license_verified": repo.license != "pending-verification",
        })
    return {"ok": True, "count": len(checks), "checks": checks}


def license_info(key: Optional[str] = None) -> Dict[str, Any]:
    selected = REPOSITORIES if not key else ([_profile_for(key)] if _profile_for(key) else [])
    rows = []
    for repo in selected:
        rows.append({
            "number": repo.number,
            "name": repo.name,
            "repo": repo.repo,
            "license": repo.license,
            "license_url": repo.license_url or repo.repo,
            "no_code_copy": repo.no_code_copy,
            "upstream_code_vendored": False,
            "license_verified": repo.license != "pending-verification",
            "attribution": f"{repo.name} — {repo.repo}; preserve upstream license/copyright notices if later vendored.",
            "notes": repo.notes,
        })
    return {"ok": bool(rows), "count": len(rows), "repositories": rows}


# ---------------------------------------------------------------------------
# Safe optional upstream bridge
# ---------------------------------------------------------------------------

def run_upstream(
    key: str,
    command: Sequence[str] | str,
    *,
    confirm: bool = False,
    dry_run: bool = False,
    timeout: int = 120,
    cwd: Optional[str] = None,
) -> Dict[str, Any]:
    repo = _profile_for(key)
    if isinstance(command, str):
        argv = shlex.split(command, posix=False)
    else:
        argv = [str(x) for x in command]
    if not argv:
        return {"ok": False, "error": "empty command"}
    # Strip OKTIMAS control flags; they are not part of the upstream command.
    argv = [a for a in argv if a.lower() not in {"confirm=true", "dry_run=true", "dry-run=true"}]
    if not argv:
        return {"ok": False, "error": "empty command"}
    preview = {"repo": repo.name if repo else key, "argv": argv, "cwd": cwd, "timeout": timeout}
    if dry_run or not confirm:
        return {
            "ok": False,
            "dry_run": True,
            "needs_confirm": True,
            "preview": preview,
            "message": "External command not executed. Re-send with confirm=true after reviewing preview; no secrets are passed.",
        }
    try:
        proc = subprocess.run(
            argv,
            cwd=cwd,
            timeout=max(1, int(timeout)),
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            shell=False,
            env=None,
            check=False,
        )
        return {
            "ok": proc.returncode == 0,
            "returncode": proc.returncode,
            "stdout": proc.stdout[-8000:],
            "stderr": proc.stderr[-8000:],
            "preview": preview,
        }
    except Exception as exc:
        return {"ok": False, "error": str(exc), "preview": preview}


# ---------------------------------------------------------------------------
# Native benchmark metrics (clean-room)
# ---------------------------------------------------------------------------

def _norm_answer(s: Any) -> str:
    text = "" if s is None else str(s)
    text = text.lower().strip()
    text = re.sub(r"\b(a|an|the)\b", " ", text)
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _tokens(s: Any) -> List[str]:
    return [t for t in _norm_answer(s).split() if t]


def exact_match(prediction: Any, gold: Any) -> float:
    return 1.0 if _norm_answer(prediction) == _norm_answer(gold) else 0.0


def token_f1(prediction: Any, gold: Any) -> float:
    pred = _tokens(prediction)
    gold = _tokens(gold)
    if not pred and not gold:
        return 1.0
    if not pred or not gold:
        return 0.0
    common = {}
    for t in pred:
        common[t] = common.get(t, 0) + 1
    overlap = 0
    gold_counts = {}
    for t in gold:
        gold_counts[t] = gold_counts.get(t, 0) + 1
    for t, c in common.items():
        overlap += min(c, gold_counts.get(t, 0))
    if overlap == 0:
        return 0.0
    precision = overlap / len(pred)
    recall = overlap / len(gold)
    return 2 * precision * recall / (precision + recall)


def qa_score(prediction: Any, gold: Any, *, unanswerable_gold: Any = None, unanswerable_prediction: Any = None) -> Dict[str, Any]:
    """HotpotQA/MuSiQue-style answer scoring; unanswerable is first-class."""
    unanswerable_words = {"unanswerable", "noanswer", "no answer", "cannot answer", "not answerable", "unknown", ""}
    gold_unanswerable = (
        gold is None
        or _norm_answer(gold) in unanswerable_words
        or (unanswerable_gold is not None and _norm_answer(unanswerable_gold) in unanswerable_words)
    )
    pred_unanswerable = (
        unanswerable_prediction is not None
        or _norm_answer(prediction) in unanswerable_words
    )
    if gold_unanswerable or pred_unanswerable:
        correct_unanswerable = gold_unanswerable and pred_unanswerable
        return {
            "exact_match": 1.0 if correct_unanswerable else 0.0,
            "f1": 1.0 if correct_unanswerable else 0.0,
            "answer_f1": 1.0 if correct_unanswerable else 0.0,
            "gold_unanswerable": gold_unanswerable,
            "prediction_unanswerable": pred_unanswerable,
            "correct_unanswerable": correct_unanswerable,
        }
    em = exact_match(prediction, gold)
    f1 = token_f1(prediction, gold)
    return {
        "exact_match": em,
        "f1": f1,
        "answer_f1": f1,
        "gold_unanswerable": False,
        "prediction_unanswerable": False,
        "correct_unanswerable": None,
    }


def supporting_fact_f1(pred_pairs: Sequence[Sequence[Any]], gold_pairs: Sequence[Sequence[Any]]) -> Dict[str, Any]:
    def key(p: Sequence[Any]) -> tuple:
        return (str(p[0]).strip().lower(), int(p[1]))
    pred = {key(p) for p in pred_pairs if len(p) >= 2}
    gold = {key(p) for p in gold_pairs if len(p) >= 2}
    tp = len(pred & gold)
    precision = tp / len(pred) if pred else (1.0 if not gold else 0.0)
    recall = tp / len(gold) if gold else (1.0 if not pred else 0.0)
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"precision": precision, "recall": recall, "f1": f1, "true_positive": tp, "pred_count": len(pred), "gold_count": len(gold)}


def needle_build(needle: str, haystack: str, depth: float = 0.5, *, documents: Optional[List[str]] = None, separator: str = "\n") -> Dict[str, Any]:
    """Needle-in-a-haystack prompt builder; no LLM call."""
    depth = max(0.0, min(1.0, float(depth)))
    docs = list(documents) if documents else [haystack]
    if not docs:
        docs = [""]
    insert_at = max(0, min(len(docs) - 1, int(round(depth * (len(docs) - 1)))))
    out = list(docs)
    out.insert(insert_at, needle)
    return {"prompt": separator.join(out), "needle": needle, "depth": depth, "insert_index": insert_at, "document_count": len(out)}


def needle_score(prediction: Any, expected: Any, *, context: Optional[str] = None) -> Dict[str, Any]:
    em = exact_match(prediction, expected)
    f1 = token_f1(prediction, expected)
    contains = _norm_answer(expected) in _norm_answer(prediction) if _norm_answer(expected) else False
    retrieval_ok = None
    if context is not None:
        retrieval_ok = _norm_answer(expected) in _norm_answer(context)
    return {"exact_match": em, "f1": f1, "contains_answer": contains, "retrieval_ok": retrieval_ok}


def ragtruth_score(answer: Any, context: Any, gold: Any = None) -> Dict[str, Any]:
    """Clean-room unsupported-claim heuristic; NOT the full RAGTruth judge."""
    answer_tokens = set(_tokens(answer))
    context_tokens = set(_tokens(context))
    if not answer_tokens:
        support = 1.0
    else:
        support = len(answer_tokens & context_tokens) / len(answer_tokens)
    hallucination = max(0.0, 1.0 - support)
    answer_f1 = token_f1(answer, gold) if gold is not None else None
    return {
        "support": round(support, 4),
        "hallucination_rate": round(hallucination, 4),
        "answer_f1": answer_f1,
        "note": "Token-support heuristic; use upstream RAGTruth + human/calibrated judge for official scores.",
    }


def crag_score(prediction: Any, gold: Any, retrieved: Optional[List[Any]] = None, relevant: Optional[List[Any]] = None) -> Dict[str, Any]:
    ans = qa_score(prediction, gold)
    retrieval_precision = None
    retrieval_recall = None
    if retrieved is not None and relevant is not None:
        r = {_norm_answer(x) for x in retrieved}
        g = {_norm_answer(x) for x in relevant}
        tp = len(r & g)
        retrieval_precision = tp / len(r) if r else (1.0 if not g else 0.0)
        retrieval_recall = tp / len(g) if g else (1.0 if not r else 0.0)
    return {**ans, "retrieval_precision": retrieval_precision, "retrieval_recall": retrieval_recall, "note": "Clean-room CRAG-style scoring; official CRAG harness optional."}


# ---------------------------------------------------------------------------
# Native classical planning: STRIPS breadth-first search
# ---------------------------------------------------------------------------

def _cond_true(cond: str, state: set[str]) -> bool:
    cond = cond.strip()
    if cond.lower().startswith("not "):
        return cond[4:].strip() not in state
    return cond in state


def plan_strips(
    domain: Dict[str, Any],
    *,
    max_depth: int = 32,
    max_states: int = 100000,
) -> Dict[str, Any]:
    """Small native STRIPS planner. Returns first plan, not optimality proof unless BFS."""
    actions = domain.get("actions", [])
    initial = {str(x).strip() for x in domain.get("initial", domain.get("initial_state", [])) if str(x).strip()}
    goal = [str(x).strip() for x in domain.get("goal", []) if str(x).strip()]

    def goal_met(s: set[str]) -> bool:
        return all(_cond_true(g, s) for g in goal)

    if goal_met(initial):
        return {"ok": True, "plan": [], "steps": 0, "algorithm": "BFS-STRIPS", "explored": 0, "optimal_for_unit_cost": True}

    start = frozenset(initial)
    queue = deque([(start, [])])
    seen = {start}
    explored = 0
    while queue:
        state, plan = queue.popleft()
        explored += 1
        if explored > max_states:
            return {"ok": False, "error": "max_states exceeded", "explored": explored, "max_states": max_states}
        if len(plan) >= max_depth:
            continue
        for action in actions:
            name = str(action.get("name", f"a{len(plan)}"))
            pre = [str(x).strip() for x in action.get("preconditions", action.get("pre", [])) if str(x).strip()]
            if not all(_cond_true(p, set(state)) for p in pre):
                continue
            add = {str(x).strip() for x in action.get("effects_add", action.get("add", [])) if str(x).strip()}
            delete = {str(x).strip() for x in action.get("effects_del", action.get("delete", [])) if str(x).strip()}
            nxt = (set(state) - delete) | add
            f = frozenset(nxt)
            if f in seen:
                continue
            seen.add(f)
            new_plan = plan + [name]
            if goal_met(nxt):
                return {"ok": True, "plan": new_plan, "steps": len(new_plan), "algorithm": "BFS-STRIPS", "explored": explored, "optimal_for_unit_cost": True}
            queue.append((f, new_plan))
    return {"ok": False, "error": "no plan found", "explored": explored, "max_depth": max_depth}


# ---------------------------------------------------------------------------
# Native Monte Carlo Tree Search (clean-room; not upstream mctx/MuZero)
# ---------------------------------------------------------------------------

class _MCTSNode:
    __slots__ = ("state", "parent", "action", "children", "untried", "visits", "value", "player")
    def __init__(self, state: Any, parent: Optional["_MCTSNode"], action: Any, legal: List[Any], player: int = 1):
        self.state = state
        self.parent = parent
        self.action = action
        self.children: List[_MCTSNode] = []
        self.untried = list(legal)
        self.visits = 0
        self.value = 0.0
        self.player = player


def mcts_search(
    root_state: Any,
    legal_actions: Callable[[Any], List[Any]],
    transition: Callable[[Any, Any], Any],
    reward: Callable[[Any], float],
    *,
    is_terminal: Optional[Callable[[Any], bool]] = None,
    rollouts: int = 200,
    seed: int = 0,
    c: float = math.sqrt(2.0),
    max_rollout_depth: int = 64,
) -> Dict[str, Any]:
    """Single-player UCB1 MCTS. Returns best action + stats; no training."""
    rng = random.Random(seed)
    terminal = is_terminal or (lambda s: not legal_actions(s))
    root = _MCTSNode(root_state, None, None, legal_actions(root_state))
    if not root.untried:
        return {"ok": True, "action": None, "root_visits": 0, "note": "no legal actions"}

    def rollout(state: Any) -> float:
        s = state
        depth = 0
        while not terminal(s) and depth < max_rollout_depth:
            acts = legal_actions(s)
            if not acts:
                break
            s = transition(s, rng.choice(acts))
            depth += 1
        return float(reward(s))

    for _ in range(max(1, int(rollouts))):
        node = root
        # Selection
        while not node.untried and node.children and not terminal(node.state):
            total = node.visits + 1
            node = max(node.children, key=lambda ch: (ch.value / ch.visits if ch.visits else 0.0) + c * math.sqrt(math.log(total) / ch.visits if ch.visits else 1.0))
        # Expansion
        if node.untried and not terminal(node.state):
            action = node.untried.pop(rng.randrange(len(node.untried)))
            nxt = transition(node.state, action)
            child = _MCTSNode(nxt, node, action, legal_actions(nxt))
            node.children.append(child)
            node = child
        # Simulation
        value = rollout(node.state)
        # Backpropagation
        while node is not None:
            node.visits += 1
            node.value += value
            node = node.parent

    best = max(root.children, key=lambda ch: (ch.visits, ch.value / ch.visits if ch.visits else 0.0)) if root.children else None
    return {
        "ok": True,
        "action": best.action if best else None,
        "root_visits": root.visits,
        "algorithm": "UCB1-MCTS-clean-room",
        "children": [
            {"action": ch.action, "visits": ch.visits, "value": ch.value, "avg": ch.value / ch.visits if ch.visits else 0.0}
            for ch in root.children
        ],
    }


def mcts_demo(rollouts: int = 200, seed: int = 0) -> Dict[str, Any]:
    """Tiny single-player game demo; proves callable path, not upstream parity."""
    def legal(s: int) -> List[int]:
        return [1, 2] if s > 0 else []
    def trans(s: int, a: int) -> int:
        return max(0, s - a)
    def rew(s: int) -> float:
        return 1.0 if s == 0 else 0.0
    def term(s: int) -> bool:
        return s == 0
    return mcts_search(10, legal, trans, rew, is_terminal=term, rollouts=rollouts, seed=seed)


# ---------------------------------------------------------------------------
# Native SAT / SMT-lite (clean-room; upstream solvers optional)
# ---------------------------------------------------------------------------

def solve_cnf(clauses: List[List[int]], *, max_vars: Optional[int] = None) -> Dict[str, Any]:
    """DPLL CNF solver. Clauses are lists of ints; positive=var, negative=not var."""
    if max_vars is None:
        max_vars = max((abs(l) for clause in clauses for l in clause), default=0)

    def simplify(cls: List[List[int]], assign: Dict[int, bool]) -> Optional[List[List[int]]]:
        out: List[List[int]] = []
        for clause in cls:
            new = []
            sat = False
            for lit in clause:
                var = abs(lit)
                val = lit > 0
                if var in assign:
                    if assign[var] == val:
                        sat = True
                        break
                else:
                    new.append(lit)
            if sat:
                continue
            if not new:
                return None
            out.append(new)
        return out

    def dpll(cls: List[List[int]], assign: Dict[int, bool]) -> Optional[Dict[int, bool]]:
        cls = simplify(cls, assign)  # type: ignore
        if cls is None:
            return None
        if not cls:
            return assign
        # Unit propagation
        unit = next((c[0] for c in cls if len(c) == 1), None)
        if unit is not None:
            var = abs(unit)
            val = unit > 0
            if var in assign and assign[var] != val:
                return None
            na = dict(assign)
            na[var] = val
            return dpll(cls, na)
        # Choose first unassigned var
        var = next((abs(l) for c in cls for l in c if abs(l) not in assign), None)
        if var is None:
            return assign
        for val in (True, False):
            na = dict(assign)
            na[var] = val
            res = dpll(cls, na)
            if res is not None:
                return res
        return None

    model = dpll(clauses, {})
    if model is None:
        return {"ok": True, "sat": False, "model": None, "algorithm": "DPLL-clean-room"}
    full = {v: model.get(v, False) for v in range(1, max_vars + 1)}
    return {"ok": True, "sat": True, "model": full, "algorithm": "DPLL-clean-room"}


def _eval_smt(formula: Any, model: Dict[str, bool]) -> bool:
    if isinstance(formula, bool):
        return formula
    if isinstance(formula, str):
        if formula.lower() in {"true", "false"}:
            return formula.lower() == "true"
        return bool(model.get(formula, False))
    if isinstance(formula, list) and formula:
        op = str(formula[0]).lower()
        args = formula[1:]
        if op in {"and", "all"}:
            return all(_eval_smt(a, model) for a in args)
        if op in {"or", "any"}:
            return any(_eval_smt(a, model) for a in args)
        if op in {"not", "!"}:
            return not _eval_smt(args[0], model)
        if op in {"=>", "implies", "->"}:
            return (not _eval_smt(args[0], model)) or _eval_smt(args[1], model)
        if op in {"=", "=="}:
            return _eval_smt(args[0], model) == _eval_smt(args[1], model)
        if op in {"xor", "!="}:
            return _eval_smt(args[0], model) != _eval_smt(args[1], model)
    return bool(formula)


def smt_lite(formula: Any, variables: Optional[List[str]] = None) -> Dict[str, Any]:
    """Boolean SMT-lite brute force. Not cvc5; use upstream for serious SMT."""
    vars_: List[str] = list(variables or [])
    if not vars_:
        vars_ = sorted(set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", json.dumps(formula))) - {"and", "or", "not", "true", "false", "=>", "implies", "xor"})
    for mask in range(1 << len(vars_)):
        model = {v: bool(mask & (1 << i)) for i, v in enumerate(vars_)}
        if _eval_smt(formula, model):
            return {"ok": True, "sat": True, "model": model, "algorithm": "boolean-brute-force-smt-lite", "note": "Not full SMT; upstream cvc5 recommended."}
    return {"ok": True, "sat": False, "model": None, "algorithm": "boolean-brute-force-smt-lite", "note": "Not full SMT; upstream cvc5 recommended."}


# ---------------------------------------------------------------------------
# POMDP / MDP native interface
# ---------------------------------------------------------------------------

def mdp_value_iteration(
    states: List[str],
    actions: List[str],
    transitions: Dict[str, Dict[str, Dict[str, float]]],
    rewards: Dict[str, Dict[str, float]],
    *,
    gamma: float = 0.95,
    iterations: int = 100,
) -> Dict[str, Any]:
    """Finite MDP value iteration. POMDP solving remains upstream/partial."""
    value = {s: 0.0 for s in states}
    policy = {s: None for s in states}
    for _ in range(max(1, iterations)):
        new_value = dict(value)
        for s in states:
            best = None
            best_a = None
            for a in actions:
                total = rewards.get(s, {}).get(a, 0.0)
                for sp, prob in transitions.get(s, {}).get(a, {}).items():
                    total += gamma * prob * value.get(sp, 0.0)
                if best is None or total > best:
                    best = total
                    best_a = a
            new_value[s] = best or 0.0
            policy[s] = best_a
        if max((abs(new_value[s] - value[s]) for s in states), default=0.0) < 1e-9:
            value = new_value
            break
        value = new_value
    return {"ok": True, "value": value, "policy": policy, "algorithm": "MDP-value-iteration", "note": "Finite MDP, not full POMDP; POMDPs.jl/pomdp-py optional."}


# ---------------------------------------------------------------------------
# Dispatch
# ---------------------------------------------------------------------------

def native_operation(key: str, op: str, args: Dict[str, Any]) -> Dict[str, Any]:
    repo = _profile_for(key)
    number = repo.number if repo else -1
    op = (op or "check").strip().lower()
    args = dict(args or {})
    args.pop("rest", None)

    # Generic native smoke test; never fake upstream.
    if op in {"check", "native_check"}:
        return {"ok": True, "native": True, "number": number, "name": repo.name if repo else key}

    # Needle in a Haystack
    if number == 101 or key == "wave_h_needle_in_a_haystack":
        if op in {"build", "needle_build", "make"}:
            return {"ok": True, **needle_build(**args)}
        if op in {"score", "needle_score"}:
            return {"ok": True, **needle_score(**args)}

    # CRAG
    if number == 102 or key == "wave_h_crag":
        if op in {"score", "crag_score"}:
            return {"ok": True, **crag_score(**args)}

    # RAGTruth
    if number == 103 or key == "wave_h_ragtruth":
        if op in {"score", "ragtruth_score", "hallucination"}:
            return {"ok": True, **ragtruth_score(**args)}

    # HotpotQA
    if number == 104 or key == "wave_h_hotpotqa":
        if op in {"score", "qa_score"}:
            return {"ok": True, **qa_score(**args)}
        if op in {"supporting_facts", "supporting_fact_f1"}:
            return {"ok": True, **supporting_fact_f1(**args)}

    # MuSiQue
    if number == 105 or key == "wave_h_musique":
        if op in {"score", "qa_score"}:
            return {"ok": True, **qa_score(**args)}

    # Unified Planning / Fast Downward / Pyperplan
    if number in {106, 107, 108} or key in {"wave_h_unified_planning", "wave_h_fast_downward", "wave_h_pyperplan"}:
        if op in {"plan", "plan_strips", "solve"}:
            max_depth = int(args.pop("max_depth", 32))
            max_states = int(args.pop("max_states", 100000))
            domain = args.pop("domain", args)
            return {"ok": True, **plan_strips(domain, max_depth=max_depth, max_states=max_states)}

    # POMDPs
    if number in {109, 110} or key in {"wave_h_pomdps_jl", "wave_h_pomdp_py"}:
        if op in {"mdp", "mdp_value_iteration", "value_iteration"}:
            return mdp_value_iteration(**args)
        if op in {"check", "pomdp_check"}:
            return {"ok": True, "native": True, "note": "POMDP interface; upstream solver optional.", "number": number}

    # RL / MCTS
    if number in {111, 112, 113, 114, 115} or key in {"wave_h_openspiel", "wave_h_mctx", "wave_h_muzero_general", "wave_h_alpha_zero_general", "wave_h_lightzero"}:
        if op in {"mcts", "search"}:
            # Callables cannot cross registry JSON; require Python API for custom games.
            return {"ok": False, "error": "mcts requires Python callables; use brain.oktimas_wave_h.mcts_search", "demo_available": True}
        if op in {"demo", "mcts_demo"}:
            return {"ok": True, **mcts_demo(rollouts=int(args.get("rollouts", 200)), seed=int(args.get("seed", 0)))}

    # Constraints / SAT / SMT
    if number in {116, 117, 118, 119, 120} or key in {"wave_h_minizinc", "wave_h_choco_solver", "wave_h_clingo", "wave_h_cvc5", "wave_h_pysmt"}:
        if op in {"sat", "solve_cnf", "cnf"}:
            return solve_cnf(**args)
        if op in {"smt", "smt_lite", "check"}:
            return smt_lite(**args)

    # Registered generic native operation for any repo.
    if op in {"qa_score"}:
        return {"ok": True, **qa_score(**args)}
    if op in {"token_f1", "f1"}:
        return {"ok": True, "f1": token_f1(args.get("prediction"), args.get("gold"))}
    if op in {"exact_match", "em"}:
        return {"ok": True, "exact_match": exact_match(args.get("prediction"), args.get("gold"))}
    if op in {"plan", "plan_strips", "solve"}:
        max_depth = int(args.pop("max_depth", 32))
        max_states = int(args.pop("max_states", 100000))
        domain = args.pop("domain", args)
        return {"ok": True, **plan_strips(domain, max_depth=max_depth, max_states=max_states)}
    if op in {"sat", "solve_cnf", "cnf"}:
        return solve_cnf(**args)
    if op in {"smt", "smt_lite"}:
        return smt_lite(**args)
    if op in {"demo", "mcts_demo"}:
        return {"ok": True, **mcts_demo(rollouts=int(args.get("rollouts", 200)), seed=int(args.get("seed", 0)))}

    return {"ok": False, "error": f"unknown native op '{op}' for {repo.name if repo else key}", "number": number, "name": repo.name if repo else key}


def handle_repo(key: str, text: Any = "", raw: str = "", **kwargs: Any) -> Dict[str, Any]:
    """Registry-safe dispatcher; never raises. `text` may be plain command or JSON."""
    try:
        repo = _profile_for(key)
        if repo is None:
            return {"ok": False, "error": "unknown repo", "key": key, "tool_keys": TOOL_KEYS}

        args: Dict[str, Any] = {}
        op = "check"
        rest = ""
        if isinstance(text, dict):
            args = dict(text)
            op = str(args.pop("op", args.pop("command", "check")))
        else:
            s = str(text or "").strip()
            if s.startswith("{") and s.endswith("}"):
                try:
                    args = json.loads(s)
                    op = str(args.pop("op", args.pop("command", "check")))
                except Exception as exc:
                    return {"ok": False, "error": f"invalid JSON: {exc}", "repo": repo.name}
            else:
                parts = s.split(maxsplit=1)
                if parts:
                    op = parts[0].lower()
                    rest = parts[1] if len(parts) > 1 else ""
        args.update(kwargs)
        # Convenience scalar rest for CLI-like use.
        if rest and "rest" not in args:
            args["rest"] = rest
        # Allow `score {...}` / `plan {...}` JSON without requiring `native`.
        if rest and rest.strip().startswith("{") and rest.strip().endswith("}"):
            try:
                args.update(json.loads(rest))
                args.pop("rest", None)
            except Exception:
                pass

        aliases = {
            "": "check", "status": "check", "info": "check", "check": "check",
            "help": "help", "list": "check", "license": "license", "licence": "license",
            "doctor": "doctor", "health": "doctor",
            "native": "native", "run_native": "native",
            "upstream": "upstream", "run": "upstream", "exec": "upstream",
        }
        op = aliases.get(op.lower(), op.lower())

        if op == "help":
            return {"ok": True, "name": repo.name, "tool_key": tool_key(repo), "commands": ["check", "status", "info", "license", "doctor", "native <op>", "upstream <cmd> confirm=true", "help"], "native_mapping": repo.native_mapping}
        if op == "check":
            return status(tool_key(repo))
        if op == "license":
            return license_info(tool_key(repo))
        if op == "doctor":
            return doctor(tool_key(repo))
        if op == "native":
            native_op = str(args.pop("native_op", args.pop("operation", args.pop("rest", "check"))))
            # Allow `native score {...}` as rest JSON merge.
            native_parts = native_op.split(maxsplit=1)
            if len(native_parts) == 2 and native_parts[1].startswith("{") and native_parts[1].endswith("}"):
                try:
                    args.update(json.loads(native_parts[1]))
                    native_op = native_parts[0]
                except Exception:
                    pass
            elif native_op.startswith("{") and native_op.endswith("}"):
                try:
                    args.update(json.loads(native_op))
                    native_op = "check"
                except Exception:
                    pass
            return native_operation(tool_key(repo), native_op, args)
        if op == "upstream":
            command = args.pop("command", args.pop("cmd", args.pop("rest", "")))
            command_text = " ".join(command) if isinstance(command, list) else str(command)
            confirm = bool(args.pop("confirm", False)) or "confirm=true" in command_text.lower().split()
            dry_run = bool(args.pop("dry_run", False)) or "dry_run=true" in command_text.lower().split() or "dry-run=true" in command_text.lower().split()
            timeout = int(args.pop("timeout", 120))
            cwd = args.pop("cwd", None)
            return run_upstream(tool_key(repo), command, confirm=confirm, dry_run=dry_run, timeout=timeout, cwd=cwd)
        # Direct native ops are allowed; unknown native returns honest error.
        return native_operation(tool_key(repo), op, args)
    except Exception as exc:
        return {"ok": False, "error": str(exc), "key": key}


def handle_wave_h(text: Any = "", raw: str = "", **kwargs: Any) -> Dict[str, Any]:
    """Master Wave H dispatcher. `wave_h <key> ...` or `wave_h ...`."""
    s = str(text or "").strip()
    parts = s.split(maxsplit=1)
    if parts and (parts[0].lower() in {"wave_h", "wave-h", "oktimas_wave_h"}):
        s = parts[1] if len(parts) > 1 else ""
        parts = s.split(maxsplit=1)
    # If first token is a repo key/name/number, dispatch to it; else master status.
    if parts:
        key = parts[0]
        repo = _profile_for(key)
        if repo is not None:
            rest = parts[1] if len(parts) > 1 else ""
            return handle_repo(tool_key(repo), rest, raw=raw, **kwargs)
    sub = parts[0].lower() if parts else "check"
    if sub in {"list", "repos"}:
        return list_repos()
    if sub == "license":
        return license_info(parts[1] if len(parts) > 1 else None)
    if sub == "doctor":
        return doctor(parts[1] if len(parts) > 1 else None)
    if sub in {"check", "status", "info", ""}:
        return status()
    return status()


def tool_wave_h(op: str = "status", key: Optional[str] = None) -> Dict[str, Any]:
    """Registry-safe master tool. Never raises."""
    try:
        op = (op or "status").strip().lower()
        if op in {"list", "repos"}:
            return list_repos()
        if op in {"status", "check"}:
            return status(key)
        if op == "license":
            return license_info(key)
        if op == "doctor":
            return doctor(key)
        return status(key)
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


__all__ = [
    "REPOSITORIES", "BY_NUMBER", "BY_TOOL_KEY", "TOOL_KEYS", "SOURCE",
    "list_repos", "status", "doctor", "license_info", "run_upstream",
    "exact_match", "token_f1", "qa_score", "supporting_fact_f1",
    "needle_build", "needle_score", "ragtruth_score", "crag_score",
    "plan_strips", "mcts_search", "mcts_demo", "solve_cnf", "smt_lite",
    "mdp_value_iteration", "native_operation", "handle_repo", "handle_wave_h", "tool_wave_h",
]
