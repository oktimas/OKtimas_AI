"""Curated specs — new 500-list (2026-12-19), batch 18 (rows 256-270).

All 15 verified to exist on GitHub. Summaries from repo descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    256: ("Archestra", "ai-gateway",
          "Enterprise AI platform with guardrails, MCP registry, gateway and orchestrator.",
          ["mcp_gateway_plan"]),
    257: ("API Anything", "web-extract",
          "Turn any website into an API your agent can call, with self-healing when the site changes.",
          ["action_plan"]),
    258: ("AI Engineering Coach", "learning-corpus",
          "Guide for better agentic engineering.",
          ["study_plan"]),
    259: ("MR Office", "office-docs",
          "Open-source document, spreadsheet, presentation, PDF and code editors close to Microsoft Office.",
          ["template_plan"]),
    260: ("Costrict", "code-quality",
          "Strict AI coder for enterprises with AI agent, code review and completion.",
          ["pr_review"]),
    261: ("Jupyter AI", "notebook",
          "Extension that connects AI agents to computational notebooks in JupyterLab.",
          ["notebook_plan"]),
    262: ("NVIDIA Skills", "agent-skills",
          "Agent skills and plugins for NVIDIA products: physical AI, robotics, simulation, CUDA and RAG.",
          ["skill_plan"]),
    263: ("Awesome OpenClaw Usecases", "learning-corpus",
          "Collection of 50 real OpenClaw use cases for office automation, content, ops and knowledge.",
          ["study_plan"]),
    264: ("Radar", "kubernetes",
          "Open-source Kubernetes UI with built-in MCP server for AI agents: issues, topology and events.",
          ["mcp_tool_surface"]),
    265: ("mcpo", "mcp-host",
          "Simple, secure MCP-to-OpenAPI proxy server.",
          ["mcp_gateway_plan"]),
    266: ("MS-Agent", "agent-architecture",
          "Lightweight framework for agentic execution of complex tasks.",
          ["agent_spec"]),
    267: ("MCP Server Chart", "data-viz",
          "Visualization MCP server and skills with 25+ chart types for chart generation and data analysis.",
          ["viz_plan"]),
    268: ("Andee", "computer-use",
          "Personal agent on phone or Mac that uses any app like you do, with on-device memory.",
          ["action_plan"]),
    269: ("Effective HTML", "agent-skills",
          "Agent skills for useful HTML artifacts, wireframes, prototypes, plans and diagrams.",
          ["skill_plan"]),
    270: ("GLM-4.5", "model-family",
          "GLM-4.5 agentic, reasoning and coding foundation models.",
          ["study_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (44,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {44: (256, 270)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
