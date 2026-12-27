"""Curated specs — new 500-list (2026-12-19), batch 7 (rows 91-105).

All 15 verified to exist on GitHub. One (#92 TaskingAI) was already integrated
by an earlier wave and is reused.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    91: ("Easel", "social-capture",
         "Open-source AI agent for social media: discover trends, create content and publish everywhere.",
         ["schedule_plan"]),
    92: ("TaskingAI", "agent-sdk",
         "Open-source platform for AI-native application development.",
         ["agent_spec", "tool_schema"]),
    93: ("we-mp-rss", "web-extract",
         "WeChat official-account assistant: converts articles to Markdown/PDF, schedules subscriptions and generates RSS/webhooks.",
         []),
    94: ("AnyModelBot", "desktop-app",
         "Desktop AI agent and local assistant (alternative to Grok Bot / OpenAI dots / Claude Duet) with messaging-bot channels.",
         ["desktop_plan"]),
    95: ("Sphere SDK", "payments-ledger",
         "SDK for autonomous economic agents: identity, wallet and the ability to transact.",
         []),
    96: ("5ire", "desktop-app",
         "Cross-platform desktop AI assistant and MCP client compatible with major model services.",
         ["mcp_config"]),
    97: ("Pollinations", "image",
         "Open-source generative-AI platform: image and text generation APIs.",
         ["image_plan"]),
    98: ("Viper", "web-pentest",
         "Adversary simulation and red-teaming platform with an AI assistant.",
         ["engagement_plan"]),
    99: ("Awesome Harness Engineering", "docs-tooling",
         "Curated list for AI-agent harness engineering: tools, patterns, evals, memory, MCP and permissions.",
         ["docs_plan"]),
    100: ("unidbg", "malware-analysis",
         "Emulates Android native libraries (and experimental iOS) for reverse engineering.",
         ["detonation_plan"]),
    101: ("Switch", "messaging",
         "Open-source AI teammates in Slack, Teams, Discord, Telegram and Mattermost.",
         ["channel_plan"]),
    102: ("KiroCrew", "agent-harness",
         "Persistent workspace for development work that self-improves and continues beyond one session.",
         ["context_budget_plan"]),
    103: ("Hooker", "malware-analysis",
         "Frida-based reverse-engineering toolkit for Android with a user-friendly UI.",
         ["hook_plan"]),
    104: ("Gemini Skills", "agent-skills",
         "Skills for the Gemini API, SDK and model/agent interactions.",
         ["skill_plan"]),
    105: ("nono", "sandbox-runtime",
         "Agent runtime security: zero-trust, zero-setup, zero-latency agent sandboxing.",
         []),
}

DONE_WAVES: Tuple[int, ...] = (33,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {33: (91, 105)}


def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]


def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)


__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
