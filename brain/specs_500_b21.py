"""Curated specs — new 500-list (2026-12-19), batch 21 (rows 301-315).

All 15 verified to exist on GitHub. Summaries from repo descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    301: ("CyberStrike", "web-pentest",
          "Open-source AI-powered offensive security harness for automated penetration testing.",
          ["pentest_plan"]),
    302: ("Desloppify", "code-quality",
          "Agent harness to make sloppy code well-engineered and clean.",
          ["pr_review"]),
    303: ("MongoDB GenAI Showcase", "learning-corpus",
          "Examples and sample applications for RAG, AI agents and industry use cases on MongoDB.",
          ["study_plan"]),
    304: ("Rapid-MLX", "inference-serving",
          "OpenAI- and Anthropic-compatible LLM inference server for Apple Silicon built on MLX.",
          ["deploy_plan"]),
    305: ("Dembrandt", "design-system",
          "Extract any website's design system in one command: design tokens, themes, CLI and MCP server.",
          ["action_plan"]),
    306: ("Agentic Design Patterns", "agent-architecture",
          "Catalogue of agentic design patterns.",
          ["study_plan"]),
    307: ("Stop That Shit", "agent-skills",
          "Multi-platform hook and skill guard that stops coding agents from scope creep and useless checksums.",
          ["skill_plan"]),
    308: ("GPT Image Playground", "image",
          "AI image generation and editing tool for multiple image models with canvas and local storage.",
          ["action_plan"]),
    309: ("AdalFlow", "ml-framework",
          "Library to build and auto-optimize LLM applications.",
          ["action_plan"]),
    310: ("MCP Rust SDK", "mcp-host",
          "Official Rust SDK for the Model Context Protocol.",
          ["mcp_config"]),
    311: ("Hands-On AI Engineering", "learning-corpus",
          "Curated practical AI projects: OCR systems, RAG, AI agents and other use cases.",
          ["study_plan"]),
    312: ("Python Challenges", "learning-corpus",
          "Open-source Python challenge courses where an AI coding agent teaches and verifies.",
          ["study_plan"]),
    313: ("Thinking Orbs", "ui-components",
          "Dotted thought-orb loading indicators for AI and agent UIs with 9 types and dark mode.",
          ["action_plan"]),
    314: ("Clowder AI", "multi-agent",
          "Build AI teams with hard rails, soft power and shared mission.",
          ["agent_spec"]),
    315: ("Deskduet", "desktop-automation",
          "Open an Ubuntu or Debian desktop in your browser with video and sound while an AI agent works on the same system.",
          ["desktop_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (47,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {47: (301, 315)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
