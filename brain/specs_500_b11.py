"""Curated specs — new 500-list (2026-12-19), batch 11 (rows 151-165).

All 15 verified to exist on GitHub. Summaries from repo descriptions.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    151: ("MockServer", "testing",
          "HTTP(S) mock server and proxy for testing: mock APIs, inspect and modify live traffic, inject failures.",
          ["mock_plan"]),
    152: ("Codeg", "multi-agent",
          "Collaborative multi-agent AI coding workspace that aggregates sessions from Claude Code, Codex, OpenCode and others.",
          ["agent_spec"]),
    153: ("Council of High Intelligence", "multi-agent",
          "Structured multi-perspective deliberation: run full councils, focused triads or duo debates across coding agents.",
          ["debate"]),
    154: ("AI System Design Guide", "learning-corpus",
          "AI system design guide for engineers building production AI systems and evals.",
          ["study_plan"]),
    155: ("IBM ContextForge", "ai-gateway",
          "AI gateway, registry and proxy in front of any MCP, A2A or REST/gRPC API with unified endpoint and guardrails.",
          ["mcp_gateway_plan"]),
    156: ("OpenKnowledge", "wiki",
          "AI-native markdown IDE and LLM wiki for knowledge notes.",
          ["wiki_plan"]),
    157: ("GaiaNet Node", "self-hosting",
          "Install, run and deploy your own decentralized AI agent service node.",
          ["deploy_plan"]),
    158: ("SkillEvaluator", "agent-skills",
          "Multi-tier framework for evaluating AI agent skills and plugins with quality gates and security scanning.",
          ["assessment_plan"]),
    159: ("OpenAgentsControl", "agent-harness",
          "AI agent framework for plan-first development workflows with approval-based execution.",
          ["action_plan"]),
    160: ("ML Road", "learning-corpus",
          "Machine learning and agentic AI resources, practice and research.",
          ["study_plan"]),
    161: ("Infinite Gen 5", "reverse-engineering",
          "Full-auto AI reverse engineering workbench and MCP server with Ghidra, x64dbg and Unicorn.",
          ["action_plan"]),
    162: ("Human Writing", "agent-skills",
          "Chinese writing and revision skill that makes AI text read like a real person wrote it.",
          ["skill_plan"]),
    163: ("Agenta", "observability",
          "Workspace where teams build agents and automations with evaluation and observability.",
          ["llm_eval_budget"]),
    164: ("Eko", "agent-workflow",
          "Build production-ready agentic workflows with natural language.",
          ["workflow_plan"]),
    165: ("AgentOS", "sandbox-runtime",
          "Tiny, fast, Linux-compatible sandboxes powered by WebAssembly.",
          ["sandbox_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (37,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {37: (151, 165)}

def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]

def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)

__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
