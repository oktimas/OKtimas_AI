"""Curated specs — new 500-list (2026-12-19), batch 14 (rows 196-210).

All 15 verified to exist on GitHub. Summaries from repo descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    196: ("x-cmd", "terminal-shell",
          "Shell superpowers for AI agents.",
          ["action_plan"]),
    197: ("Kaiju Engine", "game-engine",
          "Open source 2D and 3D game engine in Go and Vulkan with visual tools, MCP server and Lua automation.",
          ["action_plan"]),
    198: ("Latitude", "observability",
          "Open-source observability for AI agents: find where agents fail and verify fixes against real traces.",
          ["llm_eval_budget"]),
    199: ("CISO Assistant", "compliance-audit",
          "GRC platform for risk management, compliance, audit, TPRM, privacy and reporting with 200+ frameworks.",
          ["audit_plan"]),
    200: ("Docker Agent", "agent-harness",
          "AI agent builder and runtime by Docker Engineering.",
          ["agent_spec"]),
    201: ("Claude Code Guide", "learning-corpus",
          "Claude Code guide: setup, commands, workflows, agents and skills from beginner to power user.",
          ["study_plan"]),
    202: ("RuVector", "vector-search",
          "High-performance real-time vector GNN database and agent memory built in Rust.",
          ["vector_plan"]),
    203: ("AI Cookbook", "learning-corpus",
          "Examples and tutorials to help developers build AI systems.",
          ["study_plan"]),
    204: ("99", "editor-ide",
          "Neovim AI agent.",
          ["action_plan"]),
    205: ("Kagent", "kubernetes",
          "Cloud native agentic AI platform for Kubernetes.",
          ["deploy_plan"]),
    206: ("Benji Taylor Skills", "agent-skills",
          "Skills for AI coding agents.",
          ["skill_plan"]),
    207: ("tstack", "agent-skills",
          "Daily agent skills that work with Claude Code and Codex.",
          ["skill_plan"]),
    208: ("git-sim", "vcs-release",
          "Visual layer for Git: simulate, record, replay, audit and share Git workflows.",
          ["action_plan"]),
    209: ("BuilderIO Skills", "agent-skills",
          "Skills for agents.",
          ["skill_plan"]),
    210: ("VibeTunnel", "terminal-shell",
          "Turn any browser into your terminal and command your agents on the go.",
          ["tunnel_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (40,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {40: (196, 210)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
