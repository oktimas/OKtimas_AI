"""Curated specs — new 500-list (2026-12-19), batch 4 (rows 46-60).

All 15 verified to exist on GitHub. Three (#52 agent-os, #54 zenml, #55 merlin)
were already integrated by earlier waves and are reused.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    46: ("DeskcommCRM", "crm-helpdesk",
         "Open-source AI sales OS: self-hosted CRM with native AI agents and WhatsApp integration.",
         []),
    47: ("Agent Device", "mobile-framework",
         "Open-source device layer for AI coding agents: CLI, MCP server and typed API to control devices.",
         ["agent_spec"]),
    48: ("Agy Fast", "mcp-host",
         "Non-invasive MCP accelerator plugin for Google Antigravity that cuts LLM turns.",
         ["mcp_config"]),
    49: ("Sandstorm", "sandbox-runtime",
         "Runs thousands of AI agent sandboxes on the cheapest machines.",
         ["sandbox_plan"]),
    50: ("Obsidian Second Brain", "memory",
         "Persistent memory for Claude Code, Codex and other agents, stored as plain Markdown in an Obsidian vault.",
         ["rank"]),
    51: ("Qodo Cover", "test-automation",
         "AI-powered tool for automated test generation and code-coverage improvement.",
         ["test_plan"]),
    52: ("Agent OS", "agent-workflow",
         "Injects codebase standards and writes better specs for spec-driven agent development.",
         ["spec_plan"]),
    53: ("Agentation", "ui-visual",
         "Visual feedback tool for agents: point at UI elements to report issues.",
         ["visual_plan"]),
    54: ("ZenML", "mlops-platform",
         "One AI platform from pipelines to agents: MLOps/LLMOps orchestration.",
         ["serve_plan"]),
    55: ("Merlin", "security-ops",
         "Cross-platform post-exploitation HTTP/2 command-and-control server and agent.",
         ["engagement_plan"]),
    56: ("Zerolang", "compiler",
         "The toolchain for agent-written machine code.",
         ["code_search"]),
    57: ("YouTube Automation Agent", "video",
         "Open-source self-hosted AI agent that runs a YouTube channel end to end: research, script, produce, publish.",
         ["render_plan"]),
    58: ("Binance Trading Bot", "trading-infra",
         "Automated Binance trading bot with pluggable strategies, historical backtesting and a live dashboard.",
         []),
    59: ("Mistral Vibe", "agent-harness",
         "Minimal CLI coding agent by Mistral.",
         ["context_budget_plan", "patch_plan"]),
    60: ("pstack Claude", "dev-toolchain",
         "Stack/switcher for AI coding agents (Antigravity, Claude Code, Codex, Copilot, Gemini and more).",
         ["toolchain_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (30,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {30: (46, 60)}


def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]


def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)


__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
