"""Curated specs — new 500-list (2026-12-19), batch 8 (rows 106-120).

All 15 verified to exist on GitHub. One (#108 exa-mcp-server) was already
integrated by an earlier wave and is reused.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    106: ("HyperResearch", "agent-workflow",
          "Turns Claude Code or Codex into a deep research agent: collect, search and synthesise sources.",
          ["spec_plan"]),
    107: ("Kiln", "mlops-platform",
          "Build, evaluate and optimise AI systems: evals, RAG, agents, fine-tuning and synthetic data.",
          ["llm_eval_budget"]),
    108: ("Exa MCP Server", "mcp-server",
          "Exa MCP server for web search and web crawling.",
          ["search_plan"]),
    109: ("Superduper", "ml-framework",
          "End-to-end framework for building custom AI applications and agents.",
          []),
    110: ("PPTAgent", "docs-tooling",
          "Agentic framework for reflective PowerPoint generation.",
          ["doc_plan"]),
    111: ("Vision Agent", "document-ai",
          "Agentic document extraction with vision models (now deprecated in favour of ADE).",
          ["extract_plan"]),
    112: ("MCP UI", "mcp-host",
          "UI over MCP: build next-generation UI experiences with the protocol and SDK.",
          ["mcp_config"]),
    113: ("LibreDesk", "crm-helpdesk",
          "Open-source self-hosted customer support desk in a single binary.",
          []),
    114: ("AgnesAI Models", "ai-gateway",
          "Official Agnes AI gateway and model catalogue for OpenAI-compatible text, image, video and audio models.",
          ["route_model"]),
    115: ("Astron RPA", "desktop-automation",
          "Agent-ready RPA suite with out-of-the-box automation tools.",
          ["action_plan"]),
    116: ("Awesome Agent Skills", "agent-skills",
          "Ultimate guide to Agent Skills: quickstart, resources, curated skills and utilities.",
          ["skill_plan"]),
    117: ("Kode CLI", "agent-harness",
          "Kode CLI: design for post-human workflows — one unit agent for every human and computer task.",
          ["context_budget_plan"]),
    118: ("Sparrow", "document-ai",
          "Structured data extraction, function calling and agentic workflows with ML, LLM and vision.",
          ["extract_plan"]),
    119: ("CreatorHub", "social-capture",
          "Local-first 11-platform content monitoring and matrix-operations workbench with AI analysis and MCP.",
          ["schedule_plan"]),
    120: ("TinyBase", "data-platform",
          "Reactive data store and sync engine for web and local-first apps.",
          []),
}

DONE_WAVES: Tuple[int, ...] = (34,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {34: (106, 120)}


def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]


def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)


__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
