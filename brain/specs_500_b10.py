"""Curated specs — new 500-list (2026-12-19), batch 10 (rows 136-150).

All 15 verified to exist on GitHub. Summaries from repo descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    136: ("Awesome Agentic Patterns", "agent-architecture",
          "Curated catalogue of awesome agentic AI patterns.",
          ["pattern_check"]),
    137: ("Awesome Open-Source AI", "learning-corpus",
          "Curated list of the best truly open-source AI projects, models, tools and infrastructure.",
          ["study_plan"]),
    138: ("CLI Printing Press", "dev-toolchain",
          "Finds every API's secret identity and builds the GOAT CLI for AI agents with SQLite sync.",
          ["template_plan"]),
    139: ("Hermes Agent Orange Book", "learning-corpus",
          "Hermes Agent from basics to mastery: practical guide to the Nous Research open-source agent framework.",
          ["study_plan"]),
    140: ("Scenario Skills", "agent-skills",
          "Production-ready images, video, audio and 3D from any AI agent via Scenario MCP.",
          ["skill_plan"]),
    141: ("WeChat Selkies", "desktop-app",
          "Linux web-based WeChat/QQ with AI agent skills, local Chinese input and multi-arch support.",
          ["action_plan"]),
    142: ("EvoScientist", "agent-architecture",
          "Harness vibe research with self-evolving AI scientists.",
          ["agent_spec"]),
    143: ("Magic", "workflow-orchestration",
          "All-in-one AI productivity platform: generalist agent + workflow engine + IM + collaborative office.",
          ["workflow_plan"]),
    144: ("WhoDB", "database",
          "Where data access meets operational intelligence: visual query builder and MCP server.",
          ["storage_plan"]),
    145: ("LangWatch", "test-automation",
          "Open-source agent observability and evals: trace, test, route and govern every agent.",
          ["test_plan"]),
    146: ("OpenKB", "knowledge-ontology",
          "Open LLM knowledge base for agents, RAG and retrieval.",
          ["study_plan"]),
    147: ("Hands-on Modern RL", "rl-library",
          "Hands-on curriculum from basic RL concepts to LLM alignment, RLVR and agentic systems.",
          ["study_plan"]),
    148: ("Coral", "llm-security",
          "Execution rails for agents: precise permissions and custom tools for sensitive enterprise systems.",
          ["action_plan"]),
    149: ("HTML Video", "video",
          "Programmatic video for coding agents: turn HTML, CSS and data into real MP4s.",
          ["transcode_plan"]),
    150: ("PilotDeck", "desktop-app",
          "Task-oriented AI agent productivity platform.",
          ["action_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (36,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {36: (136, 150)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
