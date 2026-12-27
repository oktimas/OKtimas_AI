"""Kimchi integration for OKTIMAS (34 · getkimchi/kimchi) — agent-harness.

Upstream : https://github.com/getkimchi/kimchi
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | context_budget_plan | patch_plan | repo_map | agent_cost_plan

What OKTIMAS does with it: Terminal coding agent powered by Kimchi's multi-model orchestration — context budgets, repo maps and patch plans.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'getkimchi/kimchi', 'name': 'Kimchi', 'license': 'Apache-2.0', 'domain': 'agent-harness', 'summary': "Terminal coding agent powered by Kimchi's multi-model orchestration — context budgets, repo maps and patch plans.", 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache License 2.0', 'link_status': 'ok', 'user_num': 34, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/getkimchi/kimchi', 'stars': 2300, 'language': 'TypeScript', 'size_kb': 46273, 'default_branch': 'master', 'pushed_at': '2026-12-20T10:40:39Z', 'archived': False, 'w2': True, 'num': 10382}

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


def is_getkimchi_kimchi_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def getkimchi_kimchi_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def getkimchi_kimchi_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def getkimchi_kimchi_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def getkimchi_kimchi_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_getkimchi_kimchi_available", "getkimchi_kimchi_get_info",
    "getkimchi_kimchi_memory_add", "getkimchi_kimchi_memory_search", "getkimchi_kimchi_run",
]
