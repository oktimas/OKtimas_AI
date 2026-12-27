"""Curated specs — new 500-list (2026-12-19), batch 3 (rows 31-45).

All 15 verified to exist on GitHub. Two (#35 coze-loop, #43 UltraRAG) were
already integrated by earlier waves and are reused, not duplicated.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    31: ("GitHub Agentic Workflows", "agent-workflow",
         "GitHub Agentic Workflows (gh-aw): define and run AI-agent workflows in GitHub repositories.",
         ["spec_plan", "acceptance_check"]),
    32: ("Drama Skills", "agent-workflow",
         "Agent skills for AI short-drama/comic production: novel-to-script, storyboards, image/video prompts and editing.",
         ["spec_plan"]),
    33: ("concurrent-ruby", "dev-toolchain",
         "Modern concurrency tools for Ruby: agents, futures, promises, thread pools and supervisors.",
         ["toolchain_plan"]),
    34: ("AI Agent Deep Dive", "docs-tooling",
         "Book/course material on building AI agents, with practical walkthroughs.",
         ["docs_plan", "docs_check"]),
    35: ("Coze Loop", "benchmark",
         "Agent optimisation platform: prompt development, tracing, evaluation and iteration.",
         ["grade", "report"]),
    36: ("ottomator-agents", "agent-sdk",
         "Open-source AI agents hosted on the oTTomator Live Agent Studio platform.",
         ["agent_spec", "tool_schema"]),
    37: ("RLinf", "post-training-rl",
         "Reinforcement learning infrastructure for embodied and agentic AI training.",
         ["train_plan", "config_review"]),
    38: ("Potpie", "code-intel",
         "Context graph for AI-native SDLC: builds a code knowledge graph over repositories.",
         ["repo_map", "symbol_index"]),
    39: ("Awesome Remote MCP Servers", "mcp-host",
         "Collection of remote MCP servers.",
         ["mcp_config"]),
    40: ("PySpur", "agent-workflow",
         "Visual playground for agentic workflows: build and iterate on agents faster.",
         ["spec_plan", "iteration_plan"]),
    41: ("Hithink Financial API", "fintech",
         "Official Tonghuashun A-share market data API/MCP/CLI: quotes, financials, indices and sectors.",
         []),
    42: ("OpenAgent", "agent-sdk",
         "Personal AI assistant powered by LLM, RAG and agent loops with computer-use support.",
         ["agent_spec", "handoff_plan"]),
    43: ("UltraRAG", "rag-graph",
         "Low-code MCP framework for building complex RAG pipelines.",
         ["route"]),
    44: ("Tabularis", "database-cli",
         "Open-source SQL workspace for MySQL/MariaDB, SQLite and PostgreSQL with many add-ons.",
         ["db_session_plan"]),
    45: ("OpenClaw-RL", "post-training-rl",
         "Train any agent simply by talking: conversational reinforcement-learning for agents.",
         ["train_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (29,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {29: (31, 45)}


def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]


def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)


__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
