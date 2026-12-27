"""Curated specs — new 500-list (2026-12-19), batch 31 (rows 451-465).

All 15 verified to exist on GitHub. Summaries from repo descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    451: ("Polyaxon", "mlops-platform",
          "AI infrastructure, orchestration and control plane.",
          ["deploy_plan"]),
    452: ("Open Terminal", "terminal-shell",
          "Remote machine API for agents.",
          ["tunnel_plan"]),
    453: ("FreeCAD MCP", "3d-cad",
          "Model Context Protocol server for FreeCAD.",
          ["mcp_tool_surface"]),
    454: ("SoL-Pi", "agent-harness",
          "Scaling auto-research loops for efficient agent harnesses.",
          ["agent_spec"]),
    455: ("GoClaw", "agent-harness",
          "OpenClaw rebuilt in Go with multi-tenant isolation, layered security and native concurrency.",
          ["agent_spec"]),
    456: ("Redamon", "web-pentest",
          "Self-hosted AI penetration testing framework that maps attack surfaces and exploits from a Kali sandbox with approval gates.",
          ["pentest_plan"]),
    457: ("Antigravity CLI", "terminal-shell",
          "Brings Antigravity agent harness reasoning, execution and orchestration into the terminal.",
          ["agent_spec"]),
    458: ("Skillshare", "agent-skills",
          "Sync skills, agents, MCP and plugins to all AI CLI tools with one command and share them with a team.",
          ["skill_plan"]),
    459: ("Twinny", "editor-ide",
          "Open-source AI coding assistant for VS Code: agent, completion, chat, edits and reviews.",
          ["action_plan"]),
    460: ("TruLens", "observability",
          "Evaluation and tracking for LLM experiments and AI agents.",
          ["llm_eval_budget"]),
    461: ("Britecharts", "data-viz",
          "Accessible charts that any page or agent can add with one script tag or validated JSON config.",
          ["viz_plan"]),
    462: ("AI Tutorial", "learning-corpus",
          "AI practice notes, latest papers and real industry lessons.",
          ["study_plan"]),
    463: ("Image to Editable PPT Skill", "agent-skills",
          "Codex skill that converts slide images, PDFs and image-based PPTX files into editable PowerPoint decks.",
          ["skill_plan"]),
    464: ("AI Novel Writing Assistant", "agent-workflow",
          "AI-native system for long-form novel writing with agents, worldbuilding, RAG and full production workflow.",
          ["workflow_plan"]),
    465: ("Designer Skills", "agent-skills",
          "Designer skills collection: agentic skills, commands and plugins for design research, systems and UI.",
          ["skill_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (57,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {57: (451, 465)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
