"""starrocks integration for OKTIMAS (3288/550) — data-platform.

Upstream : https://github.com/StarRocks/starrocks
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | partition_plan | compaction_plan | table_design | query_cost

What OKTIMAS does with it: StarRocks MPP analytical database with vectorised execution

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3288, 'slug': 'StarRocks/starrocks', 'name': 'starrocks', 'license': 'Apache-2.0', 'domain': 'data-platform', 'summary': 'StarRocks MPP analytical database with vectorised execution', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'matched signature phrases: apache license, version 2.0'}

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


def is_starrocks_starrocks_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def starrocks_starrocks_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def starrocks_starrocks_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def starrocks_starrocks_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def starrocks_starrocks_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_starrocks_starrocks_available",
    "starrocks_starrocks_get_info",
    "starrocks_starrocks_memory_add",
    "starrocks_starrocks_memory_search",
    "starrocks_starrocks_run",
]
