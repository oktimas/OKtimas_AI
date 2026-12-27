"""Curated specs — new 500-list (2026-12-19), batch 9 (rows 121-135).

All 15 verified to exist on GitHub. Summaries from repo descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    121: ("XTuner", "training-systems",
          "Next-generation training engine built for ultra-large MoE models.",
          ["train_plan"]),
    122: ("Sutskever 30 Implementations", "learning-corpus",
          "Sutskever 30 implementations: core deep learning papers rebuilt from scratch.",
          ["study_plan"]),
    123: ("OneTake", "video",
          "Motion films that never cut: every beat grows out of the one before, one continuous camera.",
          ["transcode_plan"]),
    124: ("Beautiful HTML Templates", "templating",
          "Library of HTML slide templates so any coding agent can pick the right one and produce a beautiful deck.",
          ["template_plan"]),
    125: ("ROMA", "multi-agent",
          "Recursive-Open-Meta-Agent: a meta-agent framework to build high-performance multi-agent systems.",
          ["agent_spec"]),
    126: ("Kodu Claude Coder", "agent-harness",
          "Autonomous coding agent living in the IDE; VSCode extension that builds projects step by step.",
          ["context_budget_plan"]),
    127: ("ModLens", "vision-toolkit",
          "Vision plugin for DeepSeek Harness: paste an image, get structured JSON evidence (OCR, layout, semantics).",
          ["visual_plan"]),
    128: ("AgentVerse", "multi-agent",
          "Framework to deploy multiple LLM-based agents for task-solving and simulation.",
          ["agent_spec"]),
    129: ("OmniRush GUI", "desktop-app",
          "Desktop coding agent with free access to frontier models.",
          ["action_plan"]),
    130: ("McPorter", "mcp-host",
          "Call MCPs via TypeScript, masquerading as a simple TypeScript API, or package them as a CLI.",
          ["mcp_config"]),
    131: ("FrontierAgent", "agent-harness",
          "Agent framework with native command-line TUI, ReAct and Agent Team modes.",
          ["action_plan"]),
    132: ("Peon Ping", "notification",
          "Warcraft III Peon voice notifications for Claude Code, Codex, IDEs and any AI agent.",
          ["voice_tts_plan"]),
    133: ("AutoSwarm Shadow Adapter", "workflow-orchestration",
          "Zero-modification human-in-the-loop adapter for OpenOPC's agentic DAG runtime.",
          ["workflow_plan"]),
    134: ("B Desktop Companion", "desktop-app",
          "Autonomous context-aware AI desktop companion with screen vision, ONNX voice and floating UI.",
          ["voice_assistant_plan"]),
    135: ("AG2", "multi-agent",
          "AG2 (formerly AutoGen): open-source AgentOS for multi-agent systems.",
          ["agent_spec"]),
}

DONE_WAVES: Tuple[int, ...] = (35,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {35: (121, 135)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
