"""Curated specs — new 500-list (2026-12-19), batch 23 (rows 331-345).

All 15 verified to exist on GitHub. Summaries from repo descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    331: ("Microfeed", "baas-cms",
          "Agentic CMS self-hosted on Cloudflare for podcasts, blogs, photos, videos and documents.",
          ["deploy_plan"]),
    332: ("AI Agent Interview Guide", "learning-corpus",
          "Interview guide for AI agent roles: 200+ questions, projects, resume templates and STAR answers.",
          ["study_plan"]),
    333: ("Biomni", "bioinformatics",
          "General-purpose biomedical AI agent.",
          ["agent_spec"]),
    334: ("Go Agentic Skills", "go-ecosystem",
          "Collection of Golang agentic skills.",
          ["skill_plan"]),
    335: ("DBHub", "mcp-server",
          "Token-conscious database MCP server for Postgres, MySQL, SQL Server, Oracle, SQLite and ClickHouse.",
          ["mcp_config"]),
    336: ("HolmesGPT", "observability",
          "SRE agent (CNCF sandbox project) for investigating alerts.",
          ["alert_plan"]),
    337: ("Codex Host", "multi-agent",
          "Codex-grade GUI for multi-agent coding with cross-harness delegation and group chats.",
          ["desktop_plan"]),
    338: ("Mercury Agent", "agent-harness",
          "Soul-driven AI agent with permission-hardened tools, token budgets and multi-channel access.",
          ["agent_spec"]),
    339: ("Godot AI", "game-engine",
          "Production-grade MCP server and AI tools for the Godot engine.",
          ["mcp_tool_surface"]),
    340: ("Swarm Forge", "multi-agent",
          "Simple tool for coordinating several AI agents.",
          ["action_plan"]),
    341: ("Frappe CRM", "crm-helpdesk",
          "Fully featured open-source CRM.",
          ["action_plan"]),
    342: ("Raptor", "security-ops",
          "Turns Claude Code into a general-purpose offensive and defensive security agent with rules, sub-agents and skills.",
          ["pentest_plan"]),
    343: ("Pebrel", "terminal-shell",
          "GPU-accelerated cross-platform terminal and SSH workspace with a native home for AI CLI workflows.",
          ["action_plan"]),
    344: ("Erxes", "crm-helpdesk",
          "AI-native enterprise experience OS where people work alongside AI assistants and agents.",
          ["action_plan"]),
    345: ("Container Use", "sandbox-runtime",
          "Development environments for coding agents so multiple agents work safely and independently.",
          ["sandbox_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (49,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {49: (331, 345)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
