"""Curated specs — new 500-list (2026-12-19), batch 1 (rows 1-15).

All 15 verified to exist on GitHub (audit: brain/data/empire_user_list_500_1219_audit.json).
Two of them (#10 Giskard, #12 AgentOps) were already integrated by earlier waves
and are reused, not duplicated.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    1: ("mosint", "osint",
        "Go CLI for email/domain/phone OSINT: breach checks, DNS, subdomains and metadata.",
        ["footprint_plan", "exposure_score"]),
    2: ("OnlySwitch", "desktop-app",
        "macOS menu-bar app that toggles system settings (dark mode, hidden files, keep awake).",
        ["desktop_plan"]),
    3: ("SenseNova Skills", "agent-workflow",
        "OpenSenseNova collection of reusable agent skills and tool definitions.",
        ["spec_plan", "tool_schema"]),
    4: ("Claude Code Showcase", "agent-harness",
        "Reference showcase of Claude Code configuration: agents, skills, hooks and workflows.",
        ["context_budget_plan", "repo_map"]),
    5: ("DramaClaw", "agent-workflow",
        "AI drama/short-script creation workflow with multi-agent writing stages.",
        ["spec_plan", "iteration_plan"]),
    6: ("ZCF", "dev-toolchain",
        "Zero-Config Code Flow CLI: sets up AI coding tool configs, hooks and workflows.",
        ["toolchain_plan", "hook_plan"]),
    7: ("OpenCursor", "agent-harness",
        "Open-source Cursor-style AI coding editor/agent experience.",
        ["context_budget_plan", "patch_plan"]),
    8: ("Apache Maka", "agent-sdk",
        "Apache (incubating) agent framework for building and running AI agents.",
        ["agent_spec", "tool_schema"]),
    9: ("Skill Recorder", "agent-workflow",
        "Records an interactive session into a reusable agent skill.",
        ["spec_plan", "acceptance_check"]),
    10: ("Giskard OSS", "benchmark",
         "Testing and evaluation platform for LLM agents and ML models (vulnerabilities, quality).",
         ["grade", "report"]),
    11: ("tokscale", "observability",
         "Token-usage and cost analytics for AI coding agents across tools.",
         ["agent_cost_plan", "slo_plan"]),
    12: ("AgentOps", "observability",
         "Agent observability SDK: session replay, token/cost tracking and monitoring.",
         ["agent_cost_plan", "slo_plan"]),
    13: ("Moss", "memory",
         "Semantic memory layer/SDK for AI agents (index, recall, store).",
         ["rank", "compress"]),
    14: ("BTrace", "profiling",
         "Dynamic tracing for Java: instruments bytecode at runtime to trace method calls.",
         ["profile_plan", "hotspot_report"]),
    15: ("zlib", "codec",
         "Classic zlib compression/decompression library and format.",
         ["codec_plan", "codec_quality_budget"]),
}

DONE_WAVES: Tuple[int, ...] = (27,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {27: (1, 15)}


def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]


def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)


__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
