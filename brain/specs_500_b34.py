"""Curated specs — new 500-list (2026-12-19), batch 34 (rows 496-500).

All 5 verified to exist on GitHub. Summaries from repo descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    496: ("py-xiaozhi", "voice-stack",
          "Open-source AI assistant ecosystem with MCP integrations, multimodal workflows, IoT and cross-platform voice.",
          ["agent_spec"]),
    497: ("Background Agents", "agent-harness",
          "Open-source background agents coding system.",
          ["agent_spec"]),
    498: ("Ableton MCP", "daw-audio",
          "Control Ableton Live with any LLM: create tracks, arrange clips and compose music via MCP.",
          ["mcp_tool_surface"]),
    499: ("Laminar", "observability",
          "Open-source observability platform purpose-built for AI agents.",
          ["llm_eval_budget"]),
    500: ("fli", "travel-sports",
          "Google Flights MCP server, CLI and Python library.",
          ["mcp_config"]),
}

DONE_WAVES: Tuple[int, ...] = (60,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {60: (496, 500)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
