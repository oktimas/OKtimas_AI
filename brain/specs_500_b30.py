"""Curated specs — new 500-list (2026-12-19), batch 30 (rows 436-450).

All 15 verified to exist on GitHub. Summaries from repo descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    436: ("LLM Wiki Agent", "wiki",
          "Personal knowledge base that builds and maintains itself from dropped sources.",
          ["wiki_plan"]),
    437: ("Three.js Game Skills", "web-3d",
          "Agent skills for building playable, polished Three.js browser games with graphics, UI and QA.",
          ["skill_plan"]),
    438: ("Datadog Agent", "monitoring",
          "Main repository for the Datadog Agent.",
          ["action_plan"]),
    439: ("Arrow JS", "ui-framework",
          "Tiny, performant UI framework for the agentic era with WASM sandboxes for safe code execution.",
          ["action_plan"]),
    440: ("Bang Motion", "web-animation",
          "Agent skill for browser motion graphics: openers, promos, kinetic typography and explainer styles.",
          ["skill_plan"]),
    441: ("Yomiyasu", "agent-skills",
          "Agent skill that refines AI-generated Japanese into natural Japanese.",
          ["skill_plan"]),
    442: ("DSH Windows MCP", "desktop-automation",
          "Windows desktop automation for DeepSeek Harness with an MCP client bridge and computer-use switch.",
          ["mcp_tool_surface"]),
    443: ("AI Engineer Headquarters", "learning-corpus",
          "Collection of methods, processes and systems to build stories and models.",
          ["study_plan"]),
    444: ("Claude Code Quest", "learning-corpus",
          "Claude Code guide in three levels with hands-on lessons and checked exercises.",
          ["study_plan"]),
    445: ("MCP Java SDK", "mcp-host",
          "Official Java SDK for Model Context Protocol servers and clients.",
          ["mcp_config"]),
    446: ("OpenClaw Chinese Translation", "self-hosting",
          "Chinese localized OpenClaw personal AI assistant with multi-platform chat and CLI dashboard.",
          ["deploy_plan"]),
    447: ("AI Fundamentals", "learning-corpus",
          "AI basics: GPU architecture, CUDA programming, large model basics and AI agents.",
          ["study_plan"]),
    448: ("Agent2API", "ai-gateway",
          "Local AI routing gateway that reuses existing client logins and calls 50+ AI clients through one base URL.",
          ["proxy_plan"]),
    449: ("Browserbase Skills", "agent-skills",
          "Browserbase official collection of agent skills to access the web.",
          ["skill_plan"]),
    450: ("LLM for Zotero", "scholarly-publishing",
          "Open-source research agent system for your Zotero library.",
          ["action_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (56,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {56: (436, 450)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
