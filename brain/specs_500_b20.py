"""Curated specs — new 500-list (2026-12-19), batch 20 (rows 286-300).

All 15 verified to exist on GitHub. Summaries from repo descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    286: ("optillm", "inference-serving",
          "Optimizing inference proxy for LLMs.",
          ["proxy_plan"]),
    287: ("gnhf", "agent-harness",
          "Let agents run and have fun overnight with a simple prompt.",
          ["action_plan"]),
    288: ("fx", "agent-harness",
          "Unix-like coding agent.",
          ["agent_spec"]),
    289: ("53AI Hub", "wiki",
          "Open-source AI portal and knowledge base for enterprise knowledge, agents, prompts and tools.",
          ["wiki_plan"]),
    290: ("EdgeEver", "notes",
          "AI-native note-taking app with rich notes, whiteboards, mind maps and all-platform sync.",
          ["notes_plan"]),
    291: ("Cumora", "messaging",
          "Cross-platform team chat where AI agents are first-class teammates.",
          ["action_plan"]),
    292: ("DocETL", "data-platform",
          "System for agentic LLM-powered data processing and ETL.",
          ["workflow_plan"]),
    293: ("Micro Agent", "agent-harness",
          "AI agent that writes useful code for you.",
          ["agent_spec"]),
    294: ("AI Robots.txt", "web-media-standards",
          "List of AI agents and robots to block.",
          ["action_plan"]),
    295: ("Command Code", "agent-harness",
          "Coding agent for open models.",
          ["agent_spec"]),
    296: ("DingTalk Workspace CLI", "config-cli",
          "Cross-platform CLI that unifies DingTalk product capabilities in one package.",
          ["action_plan"]),
    297: ("Vibe Research", "quant-finance",
          "Research workbench for China A-shares, US and HK stocks with data endpoints, backtests and reports.",
          ["analysis_plan"]),
    298: ("Anything About Game", "learning-corpus",
          "Curated list of game development resources.",
          ["study_plan"]),
    299: ("Ardia", "web-browser",
          "Open-source Chromium browser with sidebar, ad blocking and a CLI for your own agents.",
          ["action_plan"]),
    300: ("Knowhere", "rag-graph",
          "Extracts, parses and outputs structured chunks ready for AI agents and RAG.",
          ["storage_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (46,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {46: (286, 300)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
