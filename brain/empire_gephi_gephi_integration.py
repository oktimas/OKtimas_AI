"""Gephi integration for OKTIMAS (1109/550) — graph-analytics.

Upstream : https://github.com/gephi/gephi
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | centrality | community_detect | graph_stats | link_prediction

What OKTIMAS does with it: Desktop graph exploration and visual analytics (Gephi).

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1109, 'slug': 'gephi/gephi', 'name': 'Gephi', 'license': 'GPL-3.0', 'domain': 'graph-analytics', 'summary': 'Desktop graph exploration and visual analytics (Gephi).', 'extra_ops': ['centrality', 'community_detect'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE.md)'}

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


def is_gephi_gephi_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def gephi_gephi_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def gephi_gephi_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def gephi_gephi_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def gephi_gephi_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_gephi_gephi_available",
    "gephi_gephi_get_info",
    "gephi_gephi_memory_add",
    "gephi_gephi_memory_search",
    "gephi_gephi_run",
]
