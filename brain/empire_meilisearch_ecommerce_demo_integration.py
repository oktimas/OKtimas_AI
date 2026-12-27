"""ecommerce-demo integration for OKTIMAS (9307/550) — search-engine.

Upstream : https://github.com/meilisearch/ecommerce-demo
License  : unverified
Tier     : native-offline
Ops      : demo | se_index_plan | se_index_check | se_index_budget | se_query_matrix

What OKTIMAS does with it: ecommerce-demo (meilisearch) — index mapping, query plan and relevance/refresh budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9307, 'slug': 'meilisearch/ecommerce-demo', 'name': 'ecommerce-demo', 'license': 'unverified', 'domain': 'search-engine', 'summary': 'ecommerce-demo (meilisearch) — index mapping, query plan and relevance/refresh budget.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'no LICENSE file found in clone and no api metadata'}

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


def is_meilisearch_ecommerce_demo_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def meilisearch_ecommerce_demo_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def meilisearch_ecommerce_demo_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def meilisearch_ecommerce_demo_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def meilisearch_ecommerce_demo_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_meilisearch_ecommerce_demo_available",
    "meilisearch_ecommerce_demo_get_info",
    "meilisearch_ecommerce_demo_memory_add",
    "meilisearch_ecommerce_demo_memory_search",
    "meilisearch_ecommerce_demo_run",
]
