"""Curated specs — new 500-list (2026-12-19), batch 17 (rows 241-255).

All 15 verified to exist on GitHub. Summaries from repo descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    241: ("Nihaixia Skill", "agent-skills",
          "Traditional Chinese medicine agent skill distilled from Nihaixia teaching materials.",
          ["skill_plan"]),
    242: ("OpenAgents", "agent-society",
          "Collaboration OS for AI agents.",
          ["agent_spec"]),
    243: ("AutoDev", "multi-agent",
          "Multi-agent coding development platform built on Kotlin Multiplatform.",
          ["agent_spec"]),
    244: ("nanoMuse", "desktop-app",
          "Open-source personal agent for every device that keeps working in the background.",
          ["desktop_plan"]),
    245: ("Kungfu", "agent-harness",
          "Keeps the same work moving across Codex, Claude, OpenCode and custom execution surfaces.",
          ["workflow_plan"]),
    246: ("Kiro", "editor-ide",
          "Agentic IDE that works alongside you from prototype to production.",
          ["action_plan"]),
    247: ("Just Bash", "sandbox-runtime",
          "Bash for agents.",
          ["sandbox_plan"]),
    248: ("LinkedIn Agent Skill", "agent-skills",
          "Agent skills for LinkedIn: posts, comments, replies, profile score and weekly plan.",
          ["skill_plan"]),
    249: ("Ruby LLM", "web-framework-ruby-php",
          "Ruby AI framework.",
          ["agent_spec"]),
    250: ("Judge0", "sandbox-runtime",
          "Sandboxed open-source online code execution system for humans and AI.",
          ["sandbox_plan"]),
    251: ("Oracle AI Developer Hub", "learning-corpus",
          "Reference apps, notebooks and workshops for RAG, vector search, AI agents and memory on Oracle AI Database.",
          ["study_plan"]),
    252: ("gptme", "terminal-shell",
          "Agent in your terminal with local tools: writes code, uses the terminal and browses the web.",
          ["agent_spec"]),
    253: ("OpenScience", "learning-science",
          "Open-source AI workbench for scientific research.",
          ["study_plan"]),
    254: ("Agent Beacon", "memory",
          "Cross-harness, self-improving memory layer for AI agents.",
          ["notes_plan"]),
    255: ("LinkedIn MCP Server", "mcp-server",
          "MCP server for LinkedIn: profiles, companies, jobs and messages for any MCP agent.",
          ["mcp_tool_surface"]),
}

DONE_WAVES: Tuple[int, ...] = (43,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {43: (241, 255)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
