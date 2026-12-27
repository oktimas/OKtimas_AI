"""Curated specs — new 500-list (2026-12-19), batch 19 (rows 271-285).

All 15 verified to exist on GitHub. Summaries from repo descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    271: ("Monocode", "desktop-app",
          "A GUI for your coding agents.",
          ["desktop_plan"]),
    272: ("Agentic RAG for Dummies", "learning-corpus",
          "Modular agentic RAG built with LangGraph to learn retrieval-augmented agents.",
          ["study_plan"]),
    273: ("Excel MCP Server", "spreadsheet",
          "Excel MCP server: let AI create and edit Excel files with charts, PivotTables, slicers and formulas.",
          ["mcp_tool_surface"]),
    274: ("David Ondrej Skills", "agent-skills",
          "Collection of personal agent skills.",
          ["skill_plan"]),
    275: ("Learn Agentic AI", "learning-corpus",
          "Course on agentic AI with Dapr, agents SDK, memory, MCP, A2A and knowledge graphs.",
          ["study_plan"]),
    276: ("Awesome Claude Agents", "multi-agent",
          "Orchestrated sub-agent development team powered by Claude Code.",
          ["agent_spec"]),
    277: ("Claude Code Book", "learning-corpus",
          "Chinese book that breaks down the agent harness skeleton and Claude Code architecture in 15 chapters.",
          ["study_plan"]),
    278: ("Zvec Grep", "search-engine",
          "Local-first search across your workspace for humans and AI agents.",
          ["action_plan"]),
    279: ("Expo Skills", "agent-skills",
          "AI agent skills for working with Expo projects and Expo Application Services.",
          ["skill_plan"]),
    280: ("Notfair Plugin", "marketing-seo",
          "Open-source SEO, GEO and marketing skills for AI agents.",
          ["skill_plan"]),
    281: ("OpenIntelligentUI", "ui-framework",
          "Open-source generative UI framework.",
          ["action_plan"]),
    282: ("Camunda", "workflow-orchestration",
          "Agentic orchestration platform.",
          ["workflow_plan"]),
    283: ("Hyper-Extract", "knowledge-ontology",
          "Turn unstructured text into structured knowledge with LLMs: graphs, hypergraphs and spatio-temporal extractions.",
          ["action_plan"]),
    284: ("Jarvis Registry", "identity-access",
          "Connect AI agents to enterprise tools through one secure MCP and agent gateway with identity and access control.",
          ["mcp_gateway_plan"]),
    285: ("Mesh-LLM", "inference-serving",
          "Distributed LLM compute shared privately or publicly to power agents and chat.",
          ["deploy_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (45,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {45: (271, 285)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
