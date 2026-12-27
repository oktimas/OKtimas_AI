"""Curated specs — new 500-list (2026-12-19), batch 2 (rows 16-30).

All 15 verified to exist on GitHub. Two (#18 AgentLaboratory, #21 aiwaves-cn/agents)
were already integrated by earlier waves and are reused, not duplicated.
Summaries are written from the repositories' own GitHub descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    16: ("typia", "data-validation",
         "Super-fast and easy runtime validators and serializers via TypeScript transformation.",
         ["schema_check", "type_map"]),
    17: ("AReaL", "post-training-rl",
         "RL Bridge for LLM-based agent applications: async reinforcement-learning training.",
         ["train_plan", "config_review"]),
    18: ("AgentLaboratory", "agent-workflow",
         "LLM-based research laboratory that automates the scientific research workflow.",
         ["spec_plan", "iteration_plan"]),
    19: ("Chat on Steroids", "mcp-host",
         "Cross-platform local MCP capabilities for ChatGPT with Chrome integration, Goal, Compact and Resume.",
         ["mcp_config", "mcp_route"]),
    20: ("Hermes Agent Self-Evolution", "self-improvement",
         "Evolutionary self-improvement for Hermes Agent: optimise skills, prompts and code with DSPy + GEPA.",
         ["fitness_gate", "mutations"]),
    21: ("AIWaves Agents", "agent-society",
         "Language-agent society framework: configurable environments and agent role collaboration.",
         ["role_plan", "debate_round"]),
    22: ("How to Build a Coding Agent", "agent-sdk",
         "Workshop that teaches building your own coding agent (Cline/Cursor-like).",
         ["agent_spec", "tool_schema"]),
    23: ("rLLM", "rl-library",
         "Democratising reinforcement learning for LLMs: RL training and rollout infrastructure.",
         ["rl_recipe", "train_plan"]),
    24: ("Monid", "mcp-host",
         "OpenRouter for agent tools: discovers, compares and calls agent/MCP tools.",
         ["mcp_config", "mcp_route"]),
    25: ("Open Agents", "agent-sdk",
         "Open-source template for building cloud-based agents.",
         ["agent_spec", "handoff_plan"]),
    26: ("OpenExecutive", "agent-sdk",
         "AI-powered virtual executive team: one coherent persona backed by 8 specialist agents.",
         ["agent_spec", "role_plan"]),
    27: ("Tuist", "build-package",
         "Infrastructure for faster, more reliable build and test workflows across developers, CI and coding agents.",
         ["build_cache_plan", "toolchain_plan"]),
    28: ("Blade", "web-framework-jvm",
         "Full-stack Java for coding agents: Postgres, login, typed React pages, durable jobs and MCP.",
         ["cli_scaffold", "workflow_plan"]),
    29: ("RuoYi AI", "agent-sdk",
         "Enterprise-grade AI agent framework with multi-provider LLM management, knowledge bases and RAG.",
         ["agent_spec", "agent_cost_plan"]),
    30: ("MimiClaw", "embedded-firmware",
         "Personal agent on a $5 chip: no OS, no Node.js, hardware agents on ESP32.",
         []),
}

DONE_WAVES: Tuple[int, ...] = (28,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {28: (16, 30)}


def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]


def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)


__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
