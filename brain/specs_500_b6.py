"""Curated specs — new 500-list (2026-12-19), batch 6 (rows 76-90).

All 15 verified to exist on GitHub. One (#77 permitio/opal) was already
integrated by an earlier wave and is reused.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    76: ("Yichen Skills", "agent-skills",
         "14 skills and a Codex plugin for research, WeChat articles, local data, transcription and more.",
         []),
    77: ("OPAL", "identity-access",
         "Policy and data administration, distribution and real-time updates on top of OPA policy agents.",
         ["policy_matrix"]),
    78: ("Fallow", "code-quality",
         "Keeps TypeScript and JavaScript codebases clean without reading every line: catches dead code and unused exports.",
         ["dead_code"]),
    79: ("CADAM", "3d-cad",
         "Open-source text-to-CAD web application.",
         []),
    80: ("Agent of Empires", "agent-harness",
         "Manages multiple Claude Code and OpenCode agents from a TUI or web UI for easy access on mobile.",
         ["context_budget_plan"]),
    81: ("VibeSDK", "serverless",
         "Open-source vibe-coding platform for building your own AI app builder.",
         ["deploy_plan"]),
    82: ("Awesome Vibe Coding", "docs-tooling",
         "Curated list of vibe-coding references for collaborating with AI to write code.",
         ["docs_plan"]),
    83: ("Code Graph RAG", "code-intel",
         "RAG for a monorepo: query, understand and edit multi-language codebases through a knowledge graph.",
         ["repo_map", "symbol_index"]),
    84: ("MCP Go SDK", "mcp-server",
         "Official Go SDK for Model Context Protocol servers and clients.",
         ["mcp_config"]),
    85: ("CC Workflow Studio", "agent-workflow",
         "Visual workflow studio for Claude Code agent workflows.",
         ["spec_plan"]),
    86: ("mirrord", "kubernetes",
         "Runs any process on your machine or in an AI agent environment as if it were a pod in your Kubernetes cluster.",
         []),
    87: ("Excalidraw Diagram Skill", "agent-skills",
         "Skill that gives coding agents the ability to generate clean Excalidraw diagrams.",
         ["skill_plan"]),
    88: ("AIGC Interview Book", "docs-tooling",
         "AIGC / LLM / AI-agent algorithm-engineer interview resource platform.",
         ["docs_plan"]),
    89: ("Olares", "self-hosting",
         "Open-source personal cloud OS for always-on agents.",
         ["serve_plan"]),
    90: ("Entire CLI", "vcs-release",
         "Hooks into your Git workflow to capture AI agent sessions as you work.",
         ["release_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (32,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {32: (76, 90)}


def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]


def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)


__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
