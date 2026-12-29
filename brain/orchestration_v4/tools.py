# -*- coding: utf-8 -*-
"""Wave B tools bridge — router + planner v4 ko OKTIMAS tool registry me.

3 tools:
  okt_route_tool(query, k)        -> top-k tools (score, risk, params, desc)
  okt_plan_v4(goal, max_steps)    -> routed multi-step plan (dry-run; kuch nahi chalta)
  okt_router_stats()              -> router index stats

Heavy imports (registry + index) pehli call par lazy hote hain — registry import
par sirf teen closures register hote hain.
"""
from __future__ import annotations

from brain.orchestration_v4.planner_v4 import execute_plan, plan_goal
from brain.orchestration_v4.tool_router import get_router
from brain.agent_teams import AgentTeam


def route_tool(query: str = "", k: int = 5) -> dict:
    """Natural query -> top-k tools (BM25 + Roman Urdu synonyms)."""
    try:
        k = max(1, min(int(k or 5), 20))
    except Exception:  # noqa: BLE001
        k = 5
    cands = get_router().search(query or "", k=k)
    return {"query": query or "", "k": k, "count": len(cands), "candidates": cands}


def plan_v4(goal: str = "", max_steps: int = 6, approve: bool = False) -> dict:
    """Goal -> routed plan. Default dry-run; approve + write-risk ke liye gated."""
    try:
        max_steps = max(1, min(int(max_steps or 6), 12))
    except Exception:  # noqa: BLE001
        max_steps = 6
    plan = plan_goal(goal or "", max_steps=max_steps)
    preview = execute_plan(plan, dry_run=True)
    return {"plan": plan, "preview": preview, "approved_write": bool(approve)}


def team_orchestrate(goal: str = "") -> dict:
    """Multi-agent team run on the blackboard (planner->researcher->builder->critic->publisher)."""
    try:
        team = AgentTeam("orchestrated")
        text = team.run_orchestrated(goal or "")
        return {"ok": True, "team": "orchestrated", "result": text}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def router_stats() -> dict:
    """Router index stats (tool count, build time)."""
    return get_router().stats()


def tool_specs() -> dict:
    return {
        "okt_route_tool": {
            "func": route_tool,
            "desc": "Wave B Tool Router: Roman Urdu/English query se top-k OKTIMAS tools "
                    "(BM25 + synonyms, risk/params ke saath). Read-only, kuch execute nahi.",
            "params": ["query", "k"],
        },
        "okt_plan_v4": {
            "func": plan_v4,
            "desc": "Planner v4: goal -> multi-step routed plan (dry-run default; "
                    "write/critical steps needs_approval; budget + verify contract).",
            "params": ["goal", "max_steps", "approve"],
        },
        "okt_router_stats": {
            "func": router_stats,
            "desc": "Tool router index stats (kitne tools index hue, build time).",
            "params": [],
        },
        "okt_team_orchestrate": {
            "func": team_orchestrate,
            "desc": "Wave B multi-agent team: planner v4 plan -> researcher -> builder -> "
                    "critic -> publisher on a shared blackboard (handoff contracts + "
                    "weighted consensus + security review).",
            "params": ["goal"],
        },
    }


__all__ = ["route_tool", "plan_v4", "router_stats", "tool_specs"]
