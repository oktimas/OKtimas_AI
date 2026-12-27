"""Claude Code Sub Agents integration for OKTIMAS (490 · lst97/claude-code-sub-agents) — agent-skills.

Upstream : https://github.com/lst97/claude-code-sub-agents
License  : MIT
Tier     : native-offline
Ops      : demo | skill_plan | skill_manifest_check | skill_token_budget | skill_matrix

What OKTIMAS does with it: Collection of specialized AI subagents for Claude Code for personal use (full-stack development). — agent-skill manifest checks, trigger planning and context budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'lst97/claude-code-sub-agents', 'name': 'Claude Code Sub Agents', 'license': 'MIT', 'domain': 'agent-skills', 'summary': 'Collection of specialized AI subagents for Claude Code for personal use (full-stack development). — agent-skill manifest checks, trigger planning and context budget.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 490, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/lst97/claude-code-sub-agents', 'stars': 1720, 'language': '', 'size_kb': 7316, 'default_branch': 'main', 'pushed_at': '2025-08-15T11:02:46Z', 'archived': False, 'w2': True, 'num': 10811}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
    "license": SPEC["license"],
    "domain": SPEC["domain"],
    "tier": "native-offline",
    "offline": True,
    "available": True,
    "ops": _er.ops_of(SPEC),
    "summary": SPEC["summary"],
    "memory_namespace": SLUG_ID,
    "link_status": SPEC.get("link_status", "unchecked"),
    "license_verified": SPEC.get("license_verified", False),
    "license_detail": SPEC.get("license_detail", ""),
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_lst97_claude_code_sub_agents_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def lst97_claude_code_sub_agents_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def lst97_claude_code_sub_agents_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def lst97_claude_code_sub_agents_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def lst97_claude_code_sub_agents_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_lst97_claude_code_sub_agents_available", "lst97_claude_code_sub_agents_get_info",
    "lst97_claude_code_sub_agents_memory_add", "lst97_claude_code_sub_agents_memory_search", "lst97_claude_code_sub_agents_run",
]
