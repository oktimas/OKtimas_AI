"""Curated specs — new 500-list (2026-12-19), batch 26 (rows 376-390).

All 15 verified to exist on GitHub. Summaries from repo descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    376: ("EasyCLIProxyAPI", "ai-gateway",
          "Desktop GUI for CLIProxyAPI that also configures popular AI agents.",
          ["proxy_plan"]),
    377: ("Tutti", "agent-society",
          "Workspace where people and agents build together.",
          ["action_plan"]),
    378: ("Erupt", "web-framework-jvm",
          "Model-driven engine for enterprise apps: UI, REST APIs, RBAC, data and AI agents from one model.",
          ["action_plan"]),
    379: ("fast-agent", "agent-sdk",
          "Code, build and evaluate agents with model and skills, MCP, ACP and A2A support.",
          ["agent_spec"]),
    380: ("Qiushi Skill", "agent-skills",
          "Skill that builds agents which investigate first, validate in practice and push until the work is done.",
          ["skill_plan"]),
    381: ("Obsidian Wiki", "memory",
          "Framework for AI agents to build and maintain a digital brain through an Obsidian wiki.",
          ["wiki_plan"]),
    382: ("LeanCTX", "long-context",
          "Context gateway for AI systems: select task-relevant context and inspect recorded evidence.",
          ["action_plan"]),
    383: ("Anything Analyzer", "network-ops",
          "Protocol analysis toolkit with browser capture, MITM proxy, JS hooks, AI analysis and MCP server.",
          ["action_plan"]),
    384: ("Google Analytics MCP", "analytics",
          "MCP server for Google Analytics so AI assistants can query reports, realtime data and property info.",
          ["mcp_config"]),
    385: ("DSHA", "desktop-automation",
          "Run DeepSeek Harness on a phone with a full Ubuntu environment, ADB and realtime AI output.",
          ["action_plan"]),
    386: ("SwiftUI Agent Skill", "agent-skills",
          "Adds expert SwiftUI best practices to AI coding tools with the Agent Skills format.",
          ["skill_plan"]),
    387: ("My Brain Is Full Crew", "notes",
          "Eight AI agents and 14 skills that organize your vault, links, meetings and email.",
          ["notes_plan"]),
    388: ("Continuous Claude v3", "agent-harness",
          "Context management for Claude Code: hooks keep state via ledgers and handoffs, plus isolated agent orchestration.",
          ["action_plan"]),
    389: ("Clipy", "video",
          "Open-source AI-native screen recorder that gives agents the transcript, key moments and screenshots.",
          ["action_plan"]),
    390: ("Reanimate", "agent-skills",
          "Claude Code skill that reverse-engineers any animation frame by frame and proves the copy matches.",
          ["skill_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (52,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {52: (376, 390)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
