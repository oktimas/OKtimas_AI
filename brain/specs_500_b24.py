"""Curated specs — new 500-list (2026-12-19), batch 24 (rows 346-360).

All 15 verified to exist on GitHub. Summaries from repo descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    346: ("Anything2Explainer", "video",
          "Agent skill that turns any topic into a narrated motion-graphics explainer video with subtitles.",
          ["transcode_plan"]),
    347: ("Paper2Poster", "document-ai",
          "Open-source multi-agent poster generation from research papers.",
          ["action_plan"]),
    348: ("OpenAI Agents JS", "agent-sdk",
          "Lightweight framework for multi-agent workflows and voice agents.",
          ["agent_spec"]),
    349: ("Awesome OpenClaw Agents", "agent-skills",
          "197 production-ready AI agent templates across 24 categories.",
          ["skill_plan"]),
    350: ("Acme", "rl-library",
          "Library of reinforcement learning components and agents.",
          ["study_plan"]),
    351: ("WSL Manager", "desktop-app",
          "GUI for Windows Subsystem for Linux and Linux VMs on Mac, with AI assistant and MCP tools.",
          ["desktop_plan"]),
    352: ("Sepia", "agent-skills",
          "De-AI writing skill for any Agent Skills-compatible agent.",
          ["skill_plan"]),
    353: ("DSH IM", "messaging",
          "Connect IM bots to DeepSeek Harness across 9 channels including Feishu, WeChat, Slack and Telegram.",
          ["action_plan"]),
    354: ("CSGHub", "mlops-platform",
          "Open-source platform for managing LLMs, datasets and applications.",
          ["deploy_plan"]),
    355: ("VulnClaw", "web-pentest",
          "AI agent and MCP toolchain for penetration testing: recon, vulnerability discovery, exploitation and reporting.",
          ["pentest_plan"]),
    356: ("Agents Anywhere", "desktop-app",
          "Open-source cross-device agent workbench.",
          ["desktop_plan"]),
    357: ("EAC Desktop", "desktop-app",
          "Desktop app that helps hundreds of DSH plugins coexist.",
          ["desktop_plan"]),
    358: ("Oracle", "reasoning",
          "Ask the oracle when stuck: invoke GPT-5 Pro with custom context and files.",
          ["action_plan"]),
    359: ("Datamodel Code Generator", "api-codegen",
          "Generate Pydantic models, dataclasses, TypedDict and msgspec structs from OpenAPI, JSON Schema, GraphQL, Avro and Protobuf.",
          ["action_plan"]),
    360: ("Claude DevTools", "observability",
          "DevTools for Claude Code: inspect session logs, tool calls, token usage, subagents and context window.",
          ["action_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (50,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {50: (346, 360)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
