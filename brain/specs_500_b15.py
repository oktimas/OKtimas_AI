"""Curated specs — new 500-list (2026-12-19), batch 15 (rows 211-225).

All 15 verified to exist on GitHub. Summaries from repo descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    211: ("Memgraph", "graph-database",
          "Open-source in-memory graph database for GraphRAG, AI memory and real-time graph analytics with Cypher.",
          ["storage_plan"]),
    212: ("ADHD", "agent-skills",
          "Skill for coding agents using tree-of-thought with pruning built on the Claude and Codex Agent SDK.",
          ["skill_plan"]),
    213: ("Mobile Agent Testers", "app-testing",
          "AI testers that use your mobile app like real users on iOS and Android phones in parallel.",
          ["apptest_plan"]),
    214: ("Papercraft", "agent-skills",
          "Agent skill to build games, interactive scenes, web pages and animations in a papercraft style.",
          ["skill_plan"]),
    215: ("Cerbos", "identity-access",
          "Open-core authorization management platform for applications, gateways, workloads and AI agents.",
          ["audit_plan"]),
    216: ("MCP C# SDK", "mcp-host",
          "Official C# SDK for Model Context Protocol servers and clients.",
          ["mcp_config"]),
    217: ("Koog", "agent-sdk",
          "JVM framework for building predictable, fault-tolerant AI agents across backend, Android and iOS.",
          ["agent_spec"]),
    218: ("HarnessRouter", "agent-harness",
          "Self-hosted unified interface for agent harnesses: run Codex, Claude Code, Hermes and others through one API.",
          ["agent_spec"]),
    219: ("Agency Swarm", "multi-agent",
          "Multi-agent orchestration framework.",
          ["agent_spec"]),
    220: ("Flint Chart", "data-viz",
          "Visualization language that lets AI agents create expressive charts from simple human-editable specs.",
          ["viz_plan"]),
    221: ("Prest", "database",
          "Instant REST and MCP APIs for PostgreSQL and MySQL with CRUD, custom SQL routes, auth and ACL.",
          ["api_test_plan"]),
    222: ("Youtu Agent", "agent-architecture",
          "Agent framework that works with open-source models.",
          ["agent_spec"]),
    223: ("Unlazy", "agent-skills",
          "Anti-laziness skill for AI agents using the Depth Tree method to split tasks and allocate budget.",
          ["skill_plan"]),
    224: ("LongMemory", "memory",
          "Local persistent memory store for LLM applications and coding agents.",
          ["notes_plan"]),
    225: ("Make Interfaces Feel Better", "agent-skills",
          "Agent skill that helps make user interfaces feel better.",
          ["skill_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (41,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {41: (211, 225)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
