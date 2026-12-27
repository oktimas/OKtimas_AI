"""Curated specs — new 500-list (2026-12-19), batch 25 (rows 361-375).

All 15 verified to exist on GitHub. Summaries from repo descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    361: ("FedML", "training-systems",
          "Unified scalable ML library for distributed training, model serving and federated learning.",
          ["action_plan"]),
    362: ("Awesome Design Skills", "agent-skills",
          "List of 67 design skill files for agentic tools.",
          ["study_plan"]),
    363: ("Morph Code", "desktop-app",
          "Native macOS SwiftUI and Go coding agent studio with live web preview, Git worktrees and terminal.",
          ["desktop_plan"]),
    364: ("Nixtla", "time-series",
          "Pre-trained time series foundation model for forecasting and anomaly detection.",
          ["action_plan"]),
    365: ("Sourcebot", "code-intel",
          "Self-hosted tool that helps humans and agents understand your codebase.",
          ["action_plan"]),
    366: ("Go Modern Guidelines", "go-ecosystem",
          "Guidelines to help AI coding agents write modern Go.",
          ["study_plan"]),
    367: ("Mirage", "sandbox-runtime",
          "Virtual terminal and filesystem for AI agents: mount S3, Drive, Slack, Gmail, GitHub and databases as files.",
          ["sandbox_plan"]),
    368: ("OpenOutreach", "email-marketing",
          "Open-source AI agent for B2B lead generation that finds people and emails them from your mailbox.",
          ["action_plan"]),
    369: ("AI DL ML Tutorials", "learning-corpus",
          "Free hands-on AI courses that run on Colab, Kaggle, Binder, Codespaces and Jupyter.",
          ["study_plan"]),
    370: ("PromptWizard", "prompt-optimization",
          "Task-aware, agent-driven prompt optimization framework.",
          ["action_plan"]),
    371: ("Mesa", "simulation",
          "Python library for agent-based modeling to simulate complex systems and emergent behavior.",
          ["sim_plan"]),
    372: ("WorkBuddy Guide", "learning-corpus",
          "Open-source practical guide to WorkBuddy with real workflows, skills, MCP and multi-agent practice.",
          ["study_plan"]),
    373: ("Letta Code", "self-improvement",
          "Agents that self-improve with experience.",
          ["agent_spec"]),
    374: ("autoMate", "computer-use",
          "AI-driven local automation assistant: computer-using agents that work from natural language.",
          ["action_plan"]),
    375: ("LazyCodex", "agent-harness",
          "Agent harness for complex codebases: project memory, planning, execution and verified completion.",
          ["agent_spec"]),
}

DONE_WAVES: Tuple[int, ...] = (51,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {51: (361, 375)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
