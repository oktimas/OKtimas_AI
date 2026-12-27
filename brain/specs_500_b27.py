"""Curated specs — new 500-list (2026-12-19), batch 27 (rows 391-405).

All 15 verified to exist on GitHub. Summaries from repo descriptions and README.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    391: ("AI Agents A-Z", "workflow-orchestration",
          "n8n workflow templates for the AI Agents A-Z episodes: digest agents, research agents and more.",
          ["template_plan"]),
    392: ("Zeron", "multi-agent",
          "Native control plane for Claude Code, Codex, Cursor, Devin and other coding agents.",
          ["action_plan"]),
    393: ("Tracecat", "security-ops",
          "Open-source agentic security automation platform.",
          ["action_plan"]),
    394: ("KiCAD MCP Server", "embedded-firmware",
          "MCP server that lets LLMs interact directly with KiCAD for printed circuit board design.",
          ["mcp_tool_surface"]),
    395: ("Unslop Anything", "agent-skills",
          "Agent skill that finds and fixes AI-looking UI and UX in mobile apps, web apps and sites.",
          ["skill_plan"]),
    396: ("opencode.nvim", "editor-ide",
          "Neovim integration for OpenCode using standard editor primitives.",
          ["action_plan"]),
    397: ("BrowserBox", "web-browser",
          "Self-hosted remote browser isolation: runs Chromium on your servers and streams to any browser.",
          ["deploy_plan"]),
    398: ("AI Engineering Interview Questions", "learning-corpus",
          "Questions and answers cheat sheet for AI engineering interviews.",
          ["study_plan"]),
    399: ("OpenBiliClaw", "recommender-systems",
          "Personal content recommendation agent that finds worthwhile content across 14 platforms.",
          ["action_plan"]),
    400: ("LiteFlow", "rule-engine",
          "Programmable component-based rule engine where AI agents orchestrate like ordinary components.",
          ["workflow_plan"]),
    401: ("ReMe", "memory",
          "Memory management kit for agents: remember, refine and manage memory.",
          ["notes_plan"]),
    402: ("abtop", "monitoring",
          "Like htop for AI coding agents: monitor sessions, tokens, context window, rate limits and ports.",
          ["action_plan"]),
    403: ("Cascadeflow", "agent-harness",
          "Cascading runtime for AI agents to optimize cost, latency, quality and policy decisions in the agent loop.",
          ["action_plan"]),
    404: ("Penguin Harness", "self-improvement",
          "Self-evolving harness operating system for recursive self-improvement.",
          ["agent_spec"]),
    405: ("Awesome Claude Video Skills", "video",
          "Open-source skills and toolkits that let coding agents make video, with 180 repos grouped by type.",
          ["study_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (53,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {53: (391, 405)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
