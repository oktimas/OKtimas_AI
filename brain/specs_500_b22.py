"""Curated specs — new 500-list (2026-12-19), batch 22 (rows 316-330).

All 15 verified to exist on GitHub. Summaries from repo descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    316: ("Serenity Skill", "quant-finance",
          "Agent skill for supply-chain bottleneck stock research.",
          ["skill_plan"]),
    317: ("TradingAgents A-Share", "quant-finance",
          "A-share multi-agent investment research framework with 7 analysts and bull/bear debate.",
          ["debate"]),
    318: ("PipeShub", "search-engine",
          "Open-source context layer for AI agents and enterprise search with permission-aware cited answers.",
          ["action_plan"]),
    319: ("Paper2Agent", "agent-architecture",
          "Multi-agent system that transforms research papers into interactive AI agents.",
          ["agent_spec"]),
    320: ("atopile", "embedded-firmware",
          "Design circuit boards with code: design reuse, validation and version control for hardware.",
          ["action_plan"]),
    321: ("Clawith", "agent-society",
          "Platform to build an AI agents company.",
          ["agent_spec"]),
    322: ("One Skill to Rule Them All", "agent-skills",
          "Meta-skill that turns session corrections and repeated workflows into improved skills.",
          ["skill_plan"]),
    323: ("AI Agent Handbook", "learning-corpus",
          "Practical guide to building enterprise AI agents across their full lifecycle.",
          ["study_plan"]),
    324: ("Playwriter", "browser-automation",
          "Chrome extension and CLI that lets agents control your browser with stateful Playwright snippets.",
          ["action_plan"]),
    325: ("OpenManus RL", "post-training-rl",
          "RL tuning for LLM agents.",
          ["agent_spec"]),
    326: ("Telegram Search", "messaging",
          "Export and fuzzy search your Telegram chat history.",
          ["action_plan"]),
    327: ("Browser Agent", "browser-automation",
          "Open-source vision-first browser agent.",
          ["agent_spec"]),
    328: ("Agentic Resource Registry", "catalog-registry",
          "Self-hosted registry to share and discover coding agent resources across a team.",
          ["action_plan"]),
    329: ("Langroid", "multi-agent",
          "Multi-agent programming framework to harness LLMs.",
          ["agent_spec"]),
    330: ("Awesome REA", "reverse-engineering",
          "Curated tools, case studies and papers for reverse engineering websites, apps, binaries, firmware and protocols.",
          ["study_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (48,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {48: (316, 330)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
