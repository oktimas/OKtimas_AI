"""meilisearch/mini-dashboard integration for OKTIMAS (8141/550) — vector-search.

Upstream : https://github.com/meilisearch/mini-dashboard
License  : MIT
Tier     : native-offline
Ops      : demo | ann_config | index_plan | recall_estimate | vector_budget

What OKTIMAS does with it: Mini Dashboard (meilisearch) — ANN index planning, recall estimates and memory budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8141, 'slug': 'meilisearch/mini-dashboard', 'name': 'meilisearch/mini-dashboard', 'license': 'MIT', 'domain': 'vector-search', 'summary': 'Mini Dashboard (meilisearch) — ANN index planning, recall estimates and memory budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_meilisearch_mini_dashboard_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def meilisearch_mini_dashboard_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def meilisearch_mini_dashboard_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def meilisearch_mini_dashboard_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def meilisearch_mini_dashboard_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_meilisearch_mini_dashboard_available",
    "meilisearch_mini_dashboard_get_info",
    "meilisearch_mini_dashboard_memory_add",
    "meilisearch_mini_dashboard_memory_search",
    "meilisearch_mini_dashboard_run",
]
