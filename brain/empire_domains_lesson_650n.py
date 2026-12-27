"""Domain + op vocabulary for Hassan's 650n list (2026-12-19).

The list is Hassan's pasted block of AI-agent, skills, MCP-server, framework,
CLI/desktop and benchmark repositories (500 URLs, verified against GitHub).

Every domain it touches already existed in `brain.empire_repos.DOMAIN_OPS`
(agent-sdk, agent-workflow, agent-harness, multi-agent, mcp-server, mcp-host,
memory, rag-graph, benchmark, computer-use, browser-automation, web-pentest,
voice-stack, video-editing, rl-environment, rl-library, learning-corpus, …).
This module adds only the one genuine gap:

    agent-skills   `SKILL.md` packages / marketplaces / rules / toolkits that
                   teach an agent how to do a job (Claude/Codex/OpenClaw skills)

Design rules (same contract as 650c / 650d / 650m):

* one auditable registry: ``DOMAINS`` -> ops with (engine, title, detail)
* ``DOMAIN_OPS`` / ``OP_IMPL`` / ``OP_PARAMS`` are derived, so an op cannot
  exist without an implementation pointer or declared parameters
* no upstream source is copied; ops run the shared native engines in
  ``brain/empire_impl_lesson_650n.py`` via ``brain.empire_engines.build_ops``
"""
from __future__ import annotations

from typing import Dict, List, Tuple

# engine -> accepted parameters (single source of truth for OP_PARAMS)
ENGINE_PARAMS: Dict[str, List[str]] = {
    "plan": ["goal", "target", "platform", "notes", "data"],
    "budget": ["count", "size", "budget", "target", "fps", "resolution"],
    "check": ["path", "data", "format", "notes", "text", "fields"],
    "matrix": ["query", "platform", "format", "language"],
    "schema": ["entity", "fields", "target"],
}

# domain -> {op: (engine, title, detail)}
DOMAINS: Dict[str, Dict[str, Tuple[str, str, List[str]]]] = {
    "agent-skills": {
        "skill_plan": ("plan", "Agent skill package plan",
                       ["trigger phrases", "inputs", "steps", "tool calls",
                        "output contract"]),
        "skill_manifest_check": ("check", "SKILL.md frontmatter / trigger check",
                                 ["name", "description", "triggers", "allowed tools",
                                  "license attribution"]),
        "skill_token_budget": ("budget", "Skill context-window budget",
                               ["skill files", "tokens", "tool schemas", "references",
                                "headroom"]),
        "skill_matrix": ("matrix", "Skill × capability matrix",
                         ["skills", "capabilities", "harnesses", "required tools",
                          "fallbacks"]),
    },
}

DOMAIN_OPS: Dict[str, List[str]] = {
    domain: list(spec.keys()) for domain, spec in DOMAINS.items()
}

OP_IMPL: Dict[str, str] = {
    op: "empire_impl_lesson_650n:" + op
    for spec in DOMAINS.values() for op in spec
}

OP_PARAMS: Dict[str, List[str]] = {
    op: list(ENGINE_PARAMS.get(meta[0], []))
    for spec in DOMAINS.values() for op, meta in spec.items()
}

OP_TITLE: Dict[str, str] = {op: meta[1] for spec in DOMAINS.values() for op, meta in spec.items()}
OP_ENGINE: Dict[str, str] = {op: meta[0] for spec in DOMAINS.values() for op, meta in spec.items()}
OP_DETAIL: Dict[str, List[str]] = {op: list(meta[2]) for spec in DOMAINS.values() for op, meta in spec.items()}


def op_catalog() -> Dict[str, int]:
    """domain -> number of ops (used by the audit + tests)."""
    return {domain: len(ops) for domain, ops in DOMAIN_OPS.items()}


__all__ = ["DOMAINS", "DOMAIN_OPS", "OP_IMPL", "OP_PARAMS", "OP_TITLE",
           "OP_ENGINE", "OP_DETAIL", "ENGINE_PARAMS", "op_catalog"]
