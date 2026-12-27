"""Domain + op vocabulary for batch #161-#852 — wave 2 (#211-#260).

Wave 2 is the agent-framework layer of Hassan's third list: agent SDKs in many
languages, multi-agent orchestration, coding-agent harnesses, and the
agent-workflow tooling around Claude Code / MCP.

New domains added here (all merged with `setdefault`, so nothing existing is
redefined):

    agent-sdk          Rig, Swarms, swarms-rs, Eino, LangChainGo, Genkit,
                       LangChain4j, Spring AI, Koog, Embabel, VoltAgent,
                       AgentUniverse, Youtu-Agent
    multi-agent        AgentVerse, ChatDev, XAgent, Lagent
    agent-harness      claude-code-router, ccusage, claude-squad, claude-flow,
                       vibe-kanban, claude-code-templates, claude-code-action,
                       claude-agent-sdk-python, claude-task-master
    agent-workflow     BMAD-METHOD, OpenSpec, agent-os, onlook, daydreams
"""
from __future__ import annotations

from typing import Dict, List

DOMAIN_OPS: Dict[str, List[str]] = {
    "agent-sdk": ["agent_spec", "tool_schema", "handoff_plan", "agent_cost_plan"],
    "multi-agent": ["role_plan", "debate_round", "consensus_check", "turn_budget"],
    "agent-harness": ["context_budget_plan", "patch_plan", "repo_map",
                      "agent_cost_plan"],
    "agent-workflow": ["spec_plan", "acceptance_check", "iteration_plan",
                       "agent_cost_plan"],
}

OP_IMPL: Dict[str, str] = {
    # agent-sdk
    "agent_spec": "batch211_impl:agent_spec",
    "tool_schema": "batch211_impl:tool_schema",
    "handoff_plan": "batch211_impl:handoff_plan",
    # multi-agent
    "role_plan": "batch211_impl:role_plan",
    "debate_round": "batch211_impl:debate_round",
    "consensus_check": "batch211_impl:consensus_check",
    "turn_budget": "batch211_impl:turn_budget",
    # agent-harness
    "context_budget_plan": "batch211_impl:context_budget_plan",
    "patch_plan": "batch211_impl:patch_plan",
    "repo_map": "batch211_impl:repo_map",
    # agent-workflow
    "spec_plan": "batch211_impl:spec_plan",
    "acceptance_check": "batch211_impl:acceptance_check",
    "iteration_plan": "batch211_impl:iteration_plan",
    # shared (reused if an earlier domain already owns the name)
    "agent_cost_plan": "batch211_impl:agent_cost_plan",
}

OP_PARAMS: Dict[str, List[str]] = {
    "agent_spec": ["name", "role", "tools", "model", "constraints"],
    "tool_schema": ["tools", "strict"],
    "handoff_plan": ["agents", "edges"],
    "agent_cost_plan": ["steps", "price_per_1k_in", "price_per_1k_out", "budget_usd"],
    "role_plan": ["task", "roles"],
    "debate_round": ["positions", "rounds"],
    "consensus_check": ["positions", "threshold"],
    "turn_budget": ["agents", "max_turns", "cost_per_turn"],
    "context_budget_plan": ["files", "window_tokens", "reserve_tokens"],
    "patch_plan": ["request", "files"],
    "repo_map": ["files", "symbols"],
    "spec_plan": ["goal", "requirements"],
    "acceptance_check": ["requirements", "evidence"],
    "iteration_plan": ["findings", "max_iterations"],
}

__all__ = ["DOMAIN_OPS", "OP_IMPL", "OP_PARAMS"]
