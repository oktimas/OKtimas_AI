"""Operator Oss integration for OKTIMAS (4999/550) — agent-society.

Upstream : https://github.com/iishyfishyy/operator-oss
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | plan | score | vote | episode_stats

What OKTIMAS does with it: Run many Claude Code (or Codex) sessions in parallel — across every project — from one screen. Local-first, git-worktree-isolated tasks, no API key.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4999, 'slug': 'iishyfishyy/operator-oss', 'name': 'Operator Oss', 'license': 'Apache-2.0', 'domain': 'agent-society', 'summary': 'Run many Claude Code (or Codex) sessions in parallel — across every project — from one screen. Local-first, git-worktree-isolated tasks, no API key.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_iishyfishyy_operator_oss_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def iishyfishyy_operator_oss_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def iishyfishyy_operator_oss_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def iishyfishyy_operator_oss_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def iishyfishyy_operator_oss_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_iishyfishyy_operator_oss_available",
    "iishyfishyy_operator_oss_get_info",
    "iishyfishyy_operator_oss_memory_add",
    "iishyfishyy_operator_oss_memory_search",
    "iishyfishyy_operator_oss_run",
]
