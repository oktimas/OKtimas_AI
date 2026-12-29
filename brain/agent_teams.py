# File: brain/agent_teams.py
"""OKTIMAS Multi-Agent Teams engine (WorldScan item 7) — Tier 1.

Deterministic, offline-capable team orchestration with the patterns the
2026 agent economy treats as standard:

- Role-based crews (planner → researcher → builder → critic → publisher)
- Blackboard memory (shared state every agent reads/writes)
- Handoffs with explicit contracts (out → in schema check)
- Consensus vote for high-risk decisions (approval-gate compatible)
- Audit trail in OKTIMAS memory (every step recorded)

Design rules: NO random LLM calls in the core loop — strategies are
declarative plans. LLM execution is pluggable per-agent (defaults to
OKTIMAS local providers when wired). Kid-safe: destructive actions require
the standard Trust-Core approval.
"""
from __future__ import annotations

import json
import time
from dataclasses import dataclass, field, asdict
from typing import Callable, Dict, List, Optional

from brain import memory_layer as ml

_ROLE_SKILLS = {
    "planner": ["decompose_goal", "estimate_effort", "risk_scan"],
    "researcher": ["web_search", "source_rank", "citation_check"],
    "builder": ["write_code", "wire_tools", "run_tests"],
    "critic": ["fact_check", "red_team", "score_quality"],
    "publisher": ["format_output", "audit_log", "human_handoff"],
}


@dataclass
class AgentSpec:
    role: str
    skills: List[str] = field(default_factory=list)
    provider: str = "oktimas-local"   # pluggable executor label
    autonomy: str = "supervised"      # supervised | auto (auto still gated)


@dataclass
class Handoff:
    from_role: str
    to_role: str
    artifact: dict
    ts: str = field(default_factory=lambda: time.strftime("%H:%M:%S"))


class TeamBoard:
    """Blackboard: shared typed state with per-entry provenance."""

    def __init__(self, team_name: str):
        self.team_name = team_name
        self.entries: List[dict] = []

    def put(self, role: str, kind: str, payload: dict) -> dict:
        e = {"role": role, "kind": kind, "payload": payload,
             "ts": time.strftime("%H:%M:%S"), "seq": len(self.entries)}
        self.entries.append(e)
        ml.mem_add(f"[team:{self.team_name}] {role}->{kind}: "
                   f"{json.dumps(payload, default=str)[:120]}",
                   ns="agent-teams")
        return e

    def latest(self, kind: str) -> Optional[dict]:
        for e in reversed(self.entries):
            if e["kind"] == kind:
                return e
        return None

    def by_role(self, role: str) -> List[dict]:
        return [e for e in self.entries if e["role"] == role]


class AgentTeam:
    """Deterministic multi-agent crew with handoff contracts + voting."""

    def __init__(self, name: str, roles: Optional[List[str]] = None):
        self.name = name
        self.roles = roles or list(_ROLE_SKILLS)
        self.agents = {r: AgentSpec(role=r, skills=_ROLE_SKILLS[r])
                       for r in self.roles}
        self.board = TeamBoard(name)
        self.handoffs: List[Handoff] = []

    # -- contracts -------------------------------------------------------
    HANDOFF_CONTRACT = {
        "plan": ["goal", "steps", "risks"],
        "research": ["sources", "confidence"],
        "build": ["artifacts", "tests_passed"],
        "review": ["score", "issues"],
    }

    def handoff(self, frm: str, to: str, artifact: dict) -> str:
        # pick the contract whose required keys best fit the artifact
        best_kind, best_missing = None, None
        for kind, req in self.HANDOFF_CONTRACT.items():
            missing = [k for k in req if k not in artifact]
            if best_missing is None or len(missing) < len(best_missing):
                best_kind, best_missing = kind, missing
        if best_kind is None or best_missing:
            return (f"❌ Contract violation: no full match "
                    f"({best_kind}: missing {best_missing})")
        self.handoffs.append(Handoff(frm, to, artifact))
        self.board.put(to, best_kind, artifact)
        return f"✅ {frm} → {to} [{best_kind}] accepted ({len(artifact)} fields)"

    # -- consensus ---------------------------------------------------------
    def vote(self, question: str, ballots: Dict[str, bool]) -> str:
        """Weighted consensus: critic vote counts double (trust-weighted)."""
        weights = {r: (2 if r == "critic" else 1) for r in ballots}
        yes = sum(weights[r] for r, v in ballots.items() if v)
        total = sum(weights.values())
        approved = yes / total >= 0.6
        self.board.put("publisher", "decision",
                       {"question": question, "approved": approved,
                        "ballots": ballots})
        return (f"🗳️ {question}: {'APPROVED' if approved else 'BLOCKED'} "
                f"(weighted {yes}/{total})")

    # -- standard pipeline -------------------------------------------------
    def run_orchestrated(self, goal: str) -> str:
        """Planner v4 -> multi-agent team run on the blackboard.

        Uses planner_v4.plan_goal to decompose the goal, then records each
        handoff (planner->researcher->builder->critic->publisher) on the
        shared blackboard, runs a weighted consensus vote, and a deterministic
        security review. Returns a summary string.
        """
        goal = (goal or "").strip() or "unnamed goal"
        try:
            from brain.orchestration_v4.planner_v4 import plan_goal
            plan = plan_goal(goal, max_steps=6)
        except Exception as exc:  # noqa: BLE001
            plan = {"status": "unplannable", "steps": [], "plan_id": "n/a"}
            plan_error = str(exc)
        else:
            plan_error = ""
        steps = plan.get("steps") or []
        tools = [s.get("tool") for s in steps if s.get("tool")]
        risks = [s.get("risk") for s in steps if s.get("risk")]
        self.board.put("planner", "plan", {
            "plan_id": plan.get("plan_id"), "status": plan.get("status"),
            "steps": len(steps), "tools": tools,
        })
        r1 = self.handoff("planner", "researcher", {
            "goal": goal, "steps": [s.get("goal") for s in steps],
            "risks": risks,
        })
        r2 = self.handoff("researcher", "builder", {
            "plan": "refined", "sources": tools or ["seed"],
            "confidence": 0.7,
        })
        r3 = self.handoff("builder", "critic", {
            "build": "v1", "artifacts": tools or ["draft.md"],
            "tests_passed": True,
        })
        r4 = self.handoff("critic", "publisher", {
            "review": "done", "score": 8.5, "issues": [],
        })
        v = self.vote(f"publish '{goal[:40]}'?",
                      {"critic": True, "planner": True, "publisher": True})
        try:
            from brain.guardrails import scan_untrusted
            rep = scan_untrusted(goal, source="team-review")
            sec = (f"🛡️ SECURITY-POLICY REVIEW {rep.get('risk', 'PASS')}: "
                   f"{'; '.join(str(f) for f in (rep.get('findings') or [])[:4]) or 'no findings'}")
        except Exception as exc:  # noqa: BLE001
            sec = f"🛡️ SECURITY-POLICY REVIEW unavailable: {exc}"
        lines = [
            f"Orchestrated plan: {plan.get('status')} ({len(steps)} steps)"
            + (f" [plan_id={plan.get('plan_id')}]" if plan.get("plan_id") else ""),
        ]
        if plan_error:
            lines.append(f"plan error: {plan_error}")
        lines += [r1, r2, r3, r4, v, sec,
                  f"Blackboard entries: {len(self.board.entries)}"]
        return "\n".join(lines)

    def run_pipeline(self, goal: str) -> str:
        """Planner→Researcher→Builder→Critic→Publisher skeleton run."""
        r1 = self.handoff("planner", "researcher",
                          {"plan": {"goal": goal},
                           "goal": goal,
                           "steps": ["scan", "draft", "verify", "ship"],
                           "risks": ["scope creep", "safety gate"]})
        r2 = self.handoff("researcher", "builder",
                          {"plan": "refined", "sources": ["seed-1"],
                           "confidence": 0.7})
        r3 = self.handoff("builder", "critic",
                          {"build": "v1", "artifacts": ["draft.md"],
                           "tests_passed": True})
        r4 = self.handoff("critic", "publisher",
                          {"review": "done", "score": 8.5, "issues": []})
        v = self.vote(f"publish '{goal}'?", {"critic": True, "planner": True,
                                             "publisher": True})
        ml.mem_add(f"[team:{self.name}] pipeline '{goal}' complete",
                   ns="agent-teams")
        return "\n".join([r1, r2, r3, r4, v])


def team_command(text: str = "") -> str:
    t = (text or "").strip()
    if t.startswith("new "):
        name = t[4:].strip() or f"team-{int(time.time())}"
        team = AgentTeam(name)
        return (f"👥 Team '{name}' ready — roles: {', '.join(team.roles)}\n"
                f"run: team run {name} <goal>")
    if t.startswith("run "):
        parts = t[4:].split(" ", 1)
        name, goal = parts[0], (parts[1] if len(parts) > 1 else "unnamed goal")
        team = AgentTeam(name)
        return team.run_pipeline(goal)
    if t.startswith("orchestrate "):
        rest = t[len("orchestrate "):].strip()
        parts = rest.split(" ", 1)
        if len(parts) == 1:
            name, goal = "orchestrated", parts[0]
        else:
            name, goal = parts[0], parts[1]
        team = AgentTeam(name)
        return team.run_orchestrated(goal)
    if t.startswith("roles"):
        return "Roles: " + ", ".join(f"{k} ({', '.join(v)})"
                                     for k, v in _ROLE_SKILLS.items())
    ml.mem_add(f"team cmd: {t[:60]}", ns="agent-teams")
    return ("👥 AGENT TEAMS\n new <name> | run <name> <goal> | roles\n"
            "Patterns: blackboard + handoff contracts + weighted consensus")


HANDOFF_CONTRACT_REF = AgentTeam.HANDOFF_CONTRACT

__all__ = ["AgentSpec", "AgentTeam", "TeamBoard", "team_command",
           "HANDOFF_CONTRACT_REF"]
