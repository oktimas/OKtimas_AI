"""Curated specs — new 500-list (2026-12-19), batch 16 (rows 226-240).

All 15 verified to exist on GitHub. Summaries from repo descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    226: ("Oil UI", "agent-skills",
          "UI design skill for coding agents: explore directions, compare side by side and refine against screenshots.",
          ["skill_plan"]),
    227: ("GZH Design Skill", "agent-skills",
          "Agent skill that turns Markdown into paste-ready WeChat article HTML with themes and checks.",
          ["skill_plan"]),
    228: ("Mike", "legaltech",
          "Open-source legal AI platform.",
          ["action_plan"]),
    229: ("Agent Service Toolkit", "agent-harness",
          "Full toolkit for running an AI agent service built with LangGraph, FastAPI and Streamlit.",
          ["agent_spec"]),
    230: ("Logfire", "observability",
          "AI observability platform for production LLM and agent systems.",
          ["llm_eval_budget"]),
    231: ("Antigravity SDK Python", "agent-sdk",
          "Python library for building AI agents on Google Antigravity.",
          ["agent_spec"]),
    232: ("Motion Design Skill", "agent-skills",
          "Universal motion design principles for AI agents: timing, easing, choreography and UI animation.",
          ["skill_plan"]),
    233: ("Embabel Agent", "jvm-ecosystem",
          "Agent framework for the JVM.",
          ["agent_spec"]),
    234: ("Open Science", "learning-science",
          "Open-source AI research workbench: local-first desktop app with skills, MCP tools and connectors.",
          ["study_plan"]),
    235: ("Ragent", "rag-graph",
          "Enterprise agentic RAG system covering document parsing, multi-route retrieval, intent, memory and MCP tools.",
          ["action_plan"]),
    236: ("Noria", "web-extract",
          "Agentic extractor for messaging platforms that scrapes web data and scores it.",
          ["action_plan"]),
    237: ("Claude Octopus", "multi-agent",
          "Run multiple AI models against the same research, design or coding task to surface disagreements.",
          ["debate"]),
    238: ("APM", "build-package",
          "Agent Package Manager by Microsoft.",
          ["action_plan"]),
    239: ("Awesome OpenClaw Tutorial", "learning-corpus",
          "OpenClaw tutorial in Chinese: install, config, skills and integrations.",
          ["study_plan"]),
    240: ("Agnes Harness", "agent-harness",
          "Pluggable agent harness for forward deployed engineering.",
          ["agent_spec"]),
}

DONE_WAVES: Tuple[int, ...] = (42,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {42: (226, 240)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
