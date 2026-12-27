"""Autonovel integration for OKTIMAS (467 · NousResearch/autonovel) — agent-workflow.

Upstream : https://github.com/NousResearch/autonovel
License  : unverified (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | spec_plan | acceptance_check | iteration_plan | agent_cost_plan

What OKTIMAS does with it: An autonomous novel writing pipeline, by Hermes Agent — spec plans, acceptance checks and iteration budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'NousResearch/autonovel', 'name': 'Autonovel', 'license': 'unverified', 'domain': 'agent-workflow', 'summary': 'An autonomous novel writing pipeline, by Hermes Agent — spec plans, acceptance checks and iteration budgets.', 'extra_ops': [], 'license_verified': False, 'license_detail': 'no licence metadata and no LICENSE file', 'link_status': 'unknown', 'user_num': 467, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/NousResearch/autonovel', 'stars': 1744, 'language': 'Python', 'size_kb': 821, 'default_branch': 'master', 'pushed_at': '2026-03-20T16:17:11Z', 'archived': False, 'w2': True, 'num': 10788}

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


def is_nousresearch_autonovel_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def nousresearch_autonovel_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def nousresearch_autonovel_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def nousresearch_autonovel_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def nousresearch_autonovel_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_nousresearch_autonovel_available", "nousresearch_autonovel_get_info",
    "nousresearch_autonovel_memory_add", "nousresearch_autonovel_memory_search", "nousresearch_autonovel_run",
]
