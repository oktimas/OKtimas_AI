"""Curated specs — new 500-list (2026-12-19), batch 28 (rows 406-420).

All 15 verified to exist on GitHub. Summaries from repo descriptions and README.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    406: ("OGAM", "inference-serving",
          "Offline AI toolkit for phone or Mac: GGUF LLMs, vision, Whisper speech-to-text, image generation and tool calling.",
          ["action_plan"]),
    407: ("LazyLLM", "multi-agent",
          "Easy way to build multi-agent LLM applications.",
          ["agent_spec"]),
    408: ("SimpleMem", "memory",
          "Efficient lifelong memory for LLM agents with text and multimodal support.",
          ["notes_plan"]),
    409: ("Golutra", "multi-agent",
          "Multi-agent AI orchestration platform that unifies Codex, Claude Code and OpenClaw into one agent system.",
          ["workflow_plan"]),
    410: ("Conductor", "agent-harness",
          "Plugin for AI coding agents that enables spec-driven development: specify, plan and implement features.",
          ["action_plan"]),
    411: ("CTF Skills", "agent-skills",
          "Agent skills for CTF challenges: web exploitation, binary pwn, crypto, reverse engineering, forensics and OSINT.",
          ["skill_plan"]),
    412: ("Manju Laoli Skill", "agent-skills",
          "AIGC short drama industrial skill with controller, sub-skills and rule library.",
          ["skill_plan"]),
    413: ("How Claude Code Works", "learning-corpus",
          "Deep dive into Claude Code internals: architecture, agent loop, context engineering and tools.",
          ["study_plan"]),
    414: ("Vibe Skills", "agent-skills",
          "Intelligent skill routing and workflow orchestration for AI agents.",
          ["skill_plan"]),
    415: ("Paper2Slides", "office-docs",
          "From paper to presentation in one click.",
          ["template_plan"]),
    416: ("Build with Claude", "catalog-registry",
          "Hub to find Claude skills, agents, commands, hooks, plugins and marketplace collections.",
          ["action_plan"]),
    417: ("DG AI Notes", "learning-corpus",
          "Tutorial series that breaks down a production Agent SDK source with TypeScript and Python versions.",
          ["study_plan"]),
    418: ("shadcn lint", "design-system",
          "Agent-first linter for Tailwind design systems: write design system rules that agents can verify.",
          ["action_plan"]),
    419: ("AgentBench", "benchmark",
          "Comprehensive benchmark to evaluate LLMs as agents.",
          ["action_plan"]),
    420: ("Mono Color Skill", "agent-skills",
          "One-ink editorial print image skill with warm paper, halftone photography and restrained typography.",
          ["skill_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (54,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {54: (406, 420)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
