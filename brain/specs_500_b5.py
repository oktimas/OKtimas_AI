"""Curated specs — new 500-list (2026-12-19), batch 5 (rows 61-75).

All 15 verified to exist on GitHub. One (#75 camel-ai/oasis) was already
integrated by an earlier wave and is reused.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    61: ("Wigolo", "web-extract",
         "Local-first web for AI coding agents: search, fetch, crawl and research over MCP.",
         ["search_plan"]),
    62: ("Peekaboo", "desktop-automation",
         "macOS CLI and MCP server that lets AI agents capture screenshots and inspect the UI.",
         ["mcp_config"]),
    63: ("DSH Context", "agent-harness",
         "Context insight plugin for DeepSeek Harness: context composition and evidence.",
         ["context_budget_plan"]),
    64: ("ComfyUI Copilot", "image",
         "AI-powered custom node for ComfyUI that automates workflows and adds intelligence.",
         ["render_plan"]),
    65: ("Auto Empirical Research Skills", "agent-workflow",
         "Agent skills for reproducible empirical research across social sciences (1,100+ skills).",
         ["spec_plan"]),
    66: ("Devspace (agent harness)", "agent-harness",
         "Minimal coding-agent harness on MCP for ChatGPT, Claude, Hermes, Grok Bot and OpenClaw.",
         ["mcp_config"]),
    67: ("Obsidian Mind", "memory",
         "Self-organising Obsidian vault that gives AI coding agents persistent memory.",
         ["rank"]),
    68: ("Skillhub", "agent-skills",
         "Self-hosted open-source agent skill registry for enterprises: publish and version skill packages.",
         ["mcp_config"]),
    69: ("MineContext", "memory",
         "Proactive context-aware AI partner: context engineering with a memory engine.",
         ["rank", "compress"]),
    70: ("ClawTeam", "multi-agent",
         "Agent swarm intelligence: one command drives full automation across a team of agents.",
         ["turn_budget"]),
    71: ("AxonHub", "ai-gateway",
         "Open-source AI gateway: any SDK to 100+ LLMs with failover, load balancing and routing.",
         ["route"]),
    72: ("MonkeyAI", "agent-workflow",
         "AI workspace for teams.",
         ["spec_plan"]),
    73: ("AI Data Science Team", "agent-workflow",
         "AI-powered data science team of agents for common data science tasks.",
         ["spec_plan", "iteration_plan"]),
    74: ("Varlock", "secrets-privacy",
         "AI-safe .env files: schemas for agents, secrets for humans.",
         []),
    75: ("OASIS", "agent-society",
         "Open Agent Social Interaction Simulations with up to one million agents.",
         ["society_step"]),
}

DONE_WAVES: Tuple[int, ...] = (31,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {31: (61, 75)}


def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]


def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)


__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
