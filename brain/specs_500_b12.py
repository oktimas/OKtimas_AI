"""Curated specs — new 500-list (2026-12-19), batch 12 (rows 166-180).

All 15 verified to exist on GitHub. Summaries from repo descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    166: ("Basic Memory", "memory",
          "Persistent memory for AI conversations built on local markdown notes.",
          ["notes_plan"]),
    167: ("AI Agents from Scratch", "learning-corpus",
          "Build AI agents yourself with local LLMs: function calling, memory and ReAct patterns.",
          ["study_plan"]),
    168: ("Gibberlink", "multi-agent",
          "Two conversational AI agents that switch from English to a sound-level protocol after confirming both are AI.",
          ["agent_spec"]),
    169: ("Agent Sandbox", "sandbox-runtime",
          "Manage isolated, stateful, singleton workloads for AI agent runtimes and reinforcement learning.",
          ["sandbox_plan"]),
    170: ("Solace Agent Mesh", "multi-agent",
          "Platform to build, test, deploy and monitor AI agents, host their tools and coordinate them.",
          ["workflow_plan"]),
    171: ("Agent Parser", "http-client",
          "PHP desktop and mobile user agent parser with Laravel support.",
          ["test_plan"]),
    172: ("Yogurt", "notes",
          "Private AI meeting notes that stay on your computer, with no meeting bot.",
          ["notes_plan"]),
    173: ("Awesome Harness Engineering", "learning-corpus",
          "Curated tools and guides for harness engineering.",
          ["study_plan"]),
    174: ("Executor", "mcp-host",
          "Integration layer for AI agents to call any OpenAPI, MCP, GraphQL or custom JS function in a secure environment.",
          ["tool_schema"]),
    175: ("MARL Papers", "rl-library",
          "Paper list of multi-agent reinforcement learning.",
          ["study_plan"]),
    176: ("Agent Client Protocol", "agent-sdk",
          "Protocol for connecting any editor to any agent.",
          ["agent_spec"]),
    177: ("Nginx Bad Bot Blocker", "waf",
          "Nginx rules to block bad bots, spam referrers, vulnerability scanners and malicious sites with anti-DDoS.",
          ["waf_plan"]),
    178: ("SimpleEnglish", "agent-skills",
          "Agent skill that makes LLMs write docs in ASD-STE100 Simplified Technical English.",
          ["skill_plan"]),
    179: ("DeepAnalyze", "data-platform",
          "Agentic LLM for autonomous data science that analyzes large data and generates analysis reports.",
          ["analysis_plan"]),
    180: ("OpenAgents", "agent-architecture",
          "Open platform for language agents in the wild.",
          ["agent_spec"]),
}

DONE_WAVES: Tuple[int, ...] = (38,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {38: (166, 180)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
