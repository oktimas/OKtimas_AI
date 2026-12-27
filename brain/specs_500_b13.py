"""Curated specs — new 500-list (2026-12-19), batch 13 (rows 181-195).

All 15 verified to exist on GitHub. Summaries from repo descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    181: ("Awesome NotebookLM Prompts", "prompt-corpus",
          "Curated collection of strong NotebookLM slide prompts for AI presentations.",
          ["study_plan"]),
    182: ("Dimensional", "robotics-middleware",
          "Agentic operating system for physical space: command humanoids, quadrupeds, drones and other hardware in natural language.",
          ["agent_spec"]),
    183: ("Epicenter", "desktop-app",
          "Build and run personal apps in TypeScript on your own computer.",
          ["desktop_plan"]),
    184: ("Unity MCP", "mcp-server",
          "AI skills, MCP tools and CLI for Unity Engine: full AI develop and test loop.",
          ["mcp_tool_surface"]),
    185: ("Thunderbolt", "ai-gateway",
          "AI assistant you control: choose your models, own your data, avoid vendor lock-in.",
          ["proxy_plan"]),
    186: ("Dagu", "workflow-orchestration",
          "Self-hostable workflow orchestrator using declarative YAML over scripts, SSH commands and containers.",
          ["workflow_plan"]),
    187: ("Freefall", "computer-use",
          "Open-source voice and screen agent for macOS that works with any model.",
          ["action_plan"]),
    188: ("Open Brain", "memory",
          "Infrastructure layer for thinking: one database, one AI gateway and one chat channel that any AI can plug into.",
          ["notes_plan"]),
    189: ("Vibe Tools", "agent-skills",
          "Gives Cursor Agent an AI team and advanced skills.",
          ["skill_plan"]),
    190: ("Integuru", "reverse-engineering",
          "AI agent that builds permissionless integrations by reverse engineering platforms' internal APIs.",
          ["action_plan"]),
    191: ("OpenBitFun", "agent-harness",
          "High-performance agent runtime in Rust with a polished desktop application.",
          ["action_plan"]),
    192: ("Liveblocks", "rtc-media",
          "Realtime infrastructure for multiplayer apps and agents.",
          ["action_plan"]),
    193: ("DaVinci Resolve MCP", "mcp-server",
          "MCP server integration for DaVinci Resolve Studio.",
          ["mcp_config"]),
    194: ("FormKit", "ui-framework",
          "Form framework for coding agents.",
          ["template_plan"]),
    195: ("All Agentic Architectures", "agent-architecture",
          "35 production-grade agentic AI architectures as a Python library and runnable textbook.",
          ["study_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (39,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {39: (181, 195)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
