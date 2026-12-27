"""Claude Squad integration for OKTIMAS (1222/550) — agent-harness.

Upstream : https://github.com/smtg-ai/claude-squad
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | patch_plan | context_budget_plan | repo_map | agent_cost_plan

What OKTIMAS does with it: Runs several coding agents in parallel terminals on isolated git worktrees and merges their results.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1222, 'slug': 'smtg-ai/claude-squad', 'name': 'Claude Squad', 'license': 'AGPL-3.0', 'domain': 'agent-harness', 'summary': 'Runs several coding agents in parallel terminals on isolated git worktrees and merges their results.', 'extra_ops': ['patch_plan', 'context_budget_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE.md)'}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": "https://github.com/" + SLUG,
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
}


def is_smtg_ai_claude_squad_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def smtg_ai_claude_squad_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def smtg_ai_claude_squad_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def smtg_ai_claude_squad_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def smtg_ai_claude_squad_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_smtg_ai_claude_squad_available",
    "smtg_ai_claude_squad_get_info",
    "smtg_ai_claude_squad_memory_add",
    "smtg_ai_claude_squad_memory_search",
    "smtg_ai_claude_squad_run",
]
