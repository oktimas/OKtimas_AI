"""Curated specs — new 500-list (2026-12-19), batch 33 (rows 481-495).

All 15 verified to exist on GitHub. Summaries from repo descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    481: ("Claude Codex Bridge", "multi-agent",
          "Visible multi-agent CLI workspace for mixing Codex, Claude, Gemini, Kimi, Qwen, Cursor and other coding agents.",
          ["action_plan"]),
    482: ("Atomic Agent", "agent-harness",
          "Local-first AI agent that runs open-weight models on your own machine via llama.cpp.",
          ["agent_spec"]),
    483: ("TinyAGI", "multi-agent",
          "Agent teams orchestrator for a one person company.",
          ["agent_spec"]),
    484: ("OpenChatCut", "video-editing",
          "Open-source local-first conversational AI video editor.",
          ["action_plan"]),
    485: ("Resume Skills", "agent-skills",
          "Agent skills for resume optimization, job applications and career development.",
          ["skill_plan"]),
    486: ("EchoBird", "desktop-app",
          "All-in-one AI desktop app: install coding CLIs, manage accounts and quotas, route models and handle voice input.",
          ["desktop_plan"]),
    487: ("Vox Director", "video",
          "Agent skill that turns one topic into a finished Vox-style paper-collage explainer video.",
          ["transcode_plan"]),
    488: ("Figma Console MCP", "design-system",
          "Design system as an API: connect AI to Figma for extraction, creation and debugging.",
          ["mcp_tool_surface"]),
    489: ("SIE", "inference-serving",
          "Open-source inference server and production cluster for the models an agent needs.",
          ["deploy_plan"]),
    490: ("Commerce Agents", "e-commerce",
          "Anthropic reference blueprint for building shopping and merchant agents with Claude.",
          ["agent_spec"]),
    491: ("AgentCore Samples", "cloud-sdk",
          "Amazon Bedrock AgentCore samples for moving AI agents into production.",
          ["study_plan"]),
    492: ("RLCard", "rl-environment",
          "Reinforcement learning and AI bots for card games like Blackjack, Leduc, Texas Hold'em and Mahjong.",
          ["study_plan"]),
    493: ("MCP Chinese Getting Started Guide", "learning-corpus",
          "Chinese quick-start guide for Model Context Protocol programming.",
          ["study_plan"]),
    494: ("Awesome Generative AI", "learning-corpus",
          "Curated list of generative AI tools, works, models and references.",
          ["study_plan"]),
    495: ("VanBlog", "baas-cms",
          "Self-hosted AI-native blog and headless CMS with an agent and MCP access.",
          ["deploy_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (59,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {59: (481, 495)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
