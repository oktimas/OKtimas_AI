"""Curated specs — new 500-list (2026-12-19), batch 32 (rows 466-480).

All 15 verified to exist on GitHub. Summaries from repo descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    466: ("Huashu Motion", "video",
          "Commercial-grade launch films made by a coding agent, with music and frame-point editing.",
          ["transcode_plan"]),
    467: ("Awesome Image Video Prompts", "prompt-corpus",
          "Copy-ready prompts for AI video and image models with outputs, sources and agent recipes.",
          ["study_plan"]),
    468: ("Sem", "code-intel",
          "Semantic version control: entity-level diffs, blame and impact analysis on top of git for coding agents.",
          ["action_plan"]),
    469: ("OneCLI", "secrets-crypto",
          "Open-source vault for the keys your AI agents use.",
          ["vault_check"]),
    470: ("Finance Skills", "quant-finance",
          "Collection of skills for AI financial analysis.",
          ["skill_plan"]),
    471: ("WA Automate", "messaging",
          "Self-hosted messaging API for Node.js with SDK, HTTP API, webhooks, n8n and MCP.",
          ["action_plan"]),
    472: ("DSH Anchored Standard", "agent-harness",
          "Two-phase DeepSeek Harness preset: minimal-aligned bootstrap, then full standard tools.",
          ["agent_spec"]),
    473: ("Maestro", "multi-agent",
          "Agent orchestration command center.",
          ["workflow_plan"]),
    474: ("PromptX", "long-context",
          "AI agent context platform.",
          ["action_plan"]),
    475: ("Cloudflare Skills", "agent-skills",
          "Skills that teach agents how to build on Cloudflare.",
          ["skill_plan"]),
    476: ("Diffusion Studio Editor", "video-editing",
          "The VS Code of video editing, built for agents.",
          ["action_plan"]),
    477: ("OpenGame", "game-engine",
          "Open agentic coding for games.",
          ["action_plan"]),
    478: ("Eta", "mobile-framework",
          "System-level Android AI agent with direct OS access beyond the sandbox.",
          ["action_plan"]),
    479: ("Google Workspace MCP", "office-docs",
          "Comprehensive Google Workspace MCP server and CLI for Gmail, Calendar, Docs, Sheets, Slides and Drive.",
          ["mcp_tool_surface"]),
    480: ("OpenSumi", "editor-ide",
          "Framework to build AI native IDE products with MCP client support.",
          ["action_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (58,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {58: (466, 480)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
