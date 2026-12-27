"""Curated spec table for batch #161-#852 — wave 2 (#211-#260).

Agent frameworks and coding-agent harnesses.  Same rules as wave 1: keyed by the
user's number, resolved against the list, licence from the audit file.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    # ---- agent-sdk ------------------------------------------------------- #
    211: ("Rig", "agent-sdk",
          "Rust agent framework with a unified LLM provider interface, tool "
          "calling and composable agent pipelines.",
          ["agent_spec", "tool_schema"]),
    212: ("Swarms", "agent-sdk",
          "Python framework for orchestrating swarms of agents with many "
          "topologies (sequential, concurrent, hierarchical, graph).",
          ["role_plan", "handoff_plan"]),
    213: ("Swarms-rs", "agent-sdk",
          "Rust port of the Swarms orchestration primitives for high-throughput "
          "agent fleets.",
          ["handoff_plan", "agent_cost_plan"]),
    214: ("Eino", "agent-sdk",
          "Go LLM application framework: typed components, graph orchestration "
          "and streaming-first agent composition.",
          ["agent_spec", "tool_schema"]),
    215: ("LangChainGo", "agent-sdk",
          "Go port of LangChain: chains, agents, memory and vector-store "
          "integrations with a functional API.",
          ["agent_spec", "handoff_plan"]),
    216: ("Genkit", "agent-sdk",
          "Firebase/Google AI framework for building AI features with typed "
          "flows, tools and tracing.",
          ["tool_schema", "agent_cost_plan"]),
    217: ("LangChain4j", "agent-sdk",
          "Java LangChain: declarative AI services, tools, memory and RAG "
          "building blocks.",
          ["agent_spec", "tool_schema"]),
    218: ("Spring AI", "agent-sdk",
          "Spring-style AI abstractions: portable chat clients, tool calling, "
          "embeddings and vector stores.",
          ["agent_spec", "agent_cost_plan"]),
    219: ("Koog", "agent-sdk",
          "Kotlin agent framework from JetBrains: typed tools, strategy graphs "
          "and durable agent state.",
          ["agent_spec", "handoff_plan"]),
    220: ("Embabel Agent", "agent-sdk",
          "JVM agent framework that plans over typed actions with goal-driven "
          "planning and state-aware execution.",
          ["handoff_plan", "agent_cost_plan"]),
    221: ("VoltAgent", "agent-sdk",
          "TypeScript agent framework with typed tools, memory, sub-agents and "
          "workflow steps.",
          ["agent_spec", "tool_schema"]),
    222: ("AgentVerse", "multi-agent",
          "Multi-agent framework exploring emergent group behaviour with "
          "configurable environments and roles.",
          ["role_plan", "debate_round"]),
    223: ("ChatDev", "multi-agent",
          "Virtual software company: role-playing agents (CEO, CTO, programmer, "
          "tester) that collaborate through structured phases.",
          ["role_plan", "consensus_check"]),
    224: ("XAgent", "multi-agent",
          "Autonomous agent with a planner, a tool agent and a summariser, all "
          "coordinated through a shared task state.",
          ["role_plan", "turn_budget"]),
    225: ("Lagent", "multi-agent",
          "Lightweight framework for building LLM agents with tool and action "
          "abstractions over PyTorch.",
          ["agent_spec", "handoff_plan"]),
    226: ("AgentUniverse", "agent-sdk",
          "Multi-agent application framework with expert-defined agents, "
          "planning and memory components.",
          ["agent_spec", "role_plan"]),
    227: ("Youtu-Agent", "agent-sdk",
          "Production agent framework for building, evaluating and training "
          "tool-using agents with configurable loops.",
          ["agent_cost_plan", "handoff_plan"]),
    # ---- agent-harness / coding agents ----------------------------------- #
    241: ("ReST-MCTS", "multi-agent",
          "Tree-search reinforced self-training that uses MCTS to collect "
          "high-quality reasoning trajectories.",
          ["handoff_plan", "consensus_check"]),
    242: ("Agentless", "agent-harness",
          "Deliberately simple software-engineering agent: localise, repair and "
          "validate in fixed phases instead of an open agent loop.",
          ["patch_plan", "repo_map"]),
    243: ("AutoCodeRover", "agent-harness",
          "Repository-level code agent that recovers issue context through AST "
          "search and patches with structured edits.",
          ["repo_map", "patch_plan"]),
    244: ("Moatless Tools", "agent-harness",
          "Minimal agent tooling for repo exploration and edit application, "
          "designed for reproducible evaluation.",
          ["repo_map", "patch_plan"]),
    245: ("RepoAgent", "agent-harness",
          "Repository-level agent that reads and updates documentation in "
          "response to code changes.",
          ["repo_map", "context_budget_plan"]),
    246: ("Paper2Code", "agent-harness",
          "Pipeline that turns a research paper into a runnable code repository "
          "in staged planning steps.",
          ["spec_plan", "iteration_plan"]),
    247: ("Claude Code Router", "agent-harness",
          "Routes Claude Code requests to different model providers by rule, "
          "with per-task model selection.",
          ["agent_cost_plan", "handoff_plan"]),
    248: ("ccusage", "agent-harness",
          "Reads Claude Code session logs and reports token usage and cost "
          "across days, projects and models.",
          ["agent_cost_plan"]),
    249: ("Claude Squad", "agent-harness",
          "Runs several coding agents in parallel terminals on isolated git "
          "worktrees and merges their results.",
          ["patch_plan", "context_budget_plan"]),
    250: ("Claude Flow", "agent-harness",
          "Multi-agent swarm orchestration for Claude Code with queued tasks, "
          "memory and hierarchical coordinators.",
          ["handoff_plan", "turn_budget"]),
    251: ("Vibe Kanban", "agent-harness",
          "Kanban board that dispatches coding-agent tasks to parallel workers "
          "and tracks their status.",
          ["patch_plan", "iteration_plan"]),
    252: ("Claude Code Templates", "agent-harness",
          "Catalogue of agents, commands and settings templates that are "
          "installed and inspected.",
          ["agent_spec", "tool_schema"]),
    253: ("Claude Code Action", "agent-harness",
          "GitHub Action that runs Claude Code on pull requests and issues "
          "inside CI.",
          ["patch_plan", "acceptance_check"]),
    254: ("Claude Agent SDK Python", "agent-sdk",
          "Official Python SDK for building agents on the Claude Agent runtime "
          "with tools and hooks.",
          ["agent_spec", "tool_schema"]),
    # ---- agent-workflow --------------------------------------------------- #
    255: ("BMAD-METHOD", "agent-workflow",
          "Breakthrough Method of Agile AI-Driven Development: analyst, PM, "
          "architect and dev agents with written artefacts between phases.",
          ["spec_plan", "acceptance_check"]),
    256: ("OpenSpec", "agent-workflow",
          "Spec-driven development workflow where change proposals are written "
          "and approved before code is generated.",
          ["spec_plan", "iteration_plan"]),
    257: ("Claude Task Master", "agent-workflow",
          "Breaks a project into a task graph with dependencies, priorities and "
          "per-task context files.",
          ["spec_plan", "iteration_plan"]),
    258: ("Agent OS", "agent-workflow",
          "Installs standards and task templates into a codebase so agents "
          "follow project conventions.",
          ["spec_plan", "acceptance_check"]),
    259: ("Onlook", "agent-workflow",
          "Visual editor that lets an agent change a running web app's UI "
          "directly in the browser.",
          ["patch_plan", "acceptance_check"]),
    260: ("Daydreams", "agent-workflow",
          "Framework for long-running autonomous agents that plan, act and "
          "remember across contexts.",
          ["iteration_plan", "context_budget_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (1, 2)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {
    **{1: (161, 210)},
    **{2: (211, 260)},
}


def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]


def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)


def curated_slugs() -> List[str]:
    from brain import user_batch_161_852 as ub
    by_num = ub.by_num()
    return [by_num[n]["slug"] for n in sorted(BATCH_SPECS) if n in by_num]


__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows",
           "covered_numbers", "curated_slugs"]
