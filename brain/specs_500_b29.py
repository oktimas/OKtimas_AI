"""Curated specs — new 500-list (2026-12-19), batch 29 (rows 421-435).

All 15 verified to exist on GitHub. Summaries from repo descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    421: ("MD2Wechat Skill", "agent-skills",
          "CLI for AI agents to write and publish WeChat articles: Markdown layout, AI images, previews and drafts.",
          ["skill_plan"]),
    422: ("Agent Academy", "learning-corpus",
          "Curated lessons on getting started building agents with Copilot Studio.",
          ["study_plan"]),
    423: ("Atmosphere", "jvm-ecosystem",
          "Portable AI agent runtime for the JVM: one agent class runs on Spring AI, LangChain4j and more.",
          ["agent_spec"]),
    424: ("Chinese Poetry API", "search-engine",
          "High-performance Chinese poetry API service with semantic search.",
          ["api_test_plan"]),
    425: ("Free Programming Resources", "learning-corpus",
          "Free programming resource collection covering languages, roadmaps, tutorials and interview questions.",
          ["study_plan"]),
    426: ("AgentENV", "sandbox-runtime",
          "Distributed platform for running agent environments at scale.",
          ["sandbox_plan"]),
    427: ("Code Interpreter API", "sandbox-runtime",
          "Open-source implementation of the ChatGPT Code Interpreter.",
          ["action_plan"]),
    428: ("Mnemosyne", "memory",
          "Zero-cloud AI memory that works everywhere, backed by SQLite with one pure-Python dependency.",
          ["notes_plan"]),
    429: ("packrun", "build-package",
          "Package runner for agents and humans, like npm.",
          ["action_plan"]),
    430: ("FireRed OpenStoryline", "video-editing",
          "AI video editing agent that turns manual editing into intention-driven directing by natural language.",
          ["action_plan"]),
    431: ("Streamer Sales", "talking-head",
          "LLM sales livestreamer model with data generation, RAG, TTS, digital human and ASR.",
          ["action_plan"]),
    432: ("Agent Toolkit for AWS", "cloud-sdk",
          "Official AWS MCP servers, skills and plugins to help AI agents build on AWS.",
          ["skill_plan"]),
    433: ("Vocode Core", "voice-stack",
          "Modular open-source library to build voice-based LLM agents.",
          ["action_plan"]),
    434: ("Science Skills", "learning-science",
          "DeepMind science skills to speed up agentic scientific workflows with better grounding.",
          ["skill_plan"]),
    435: ("CC SDD", "agent-harness",
          "Minimal spec-driven development harness with agent skills for long-running autonomous implementation.",
          ["action_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (55,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {55: (421, 435)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
