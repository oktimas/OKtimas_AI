"""StarRocks/demo integration for OKTIMAS (6895/550) — data-platform.

Upstream : https://github.com/StarRocks/demo
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | partition_plan | compaction_plan | table_design | query_cost

What OKTIMAS does with it: Demo (StarRocks) — platform plans, table/config checks and capacity budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6895, 'slug': 'StarRocks/demo', 'name': 'StarRocks/demo', 'license': 'Apache-2.0', 'domain': 'data-platform', 'summary': 'Demo (StarRocks) — platform plans, table/config checks and capacity budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_starrocks_demo_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def starrocks_demo_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def starrocks_demo_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def starrocks_demo_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def starrocks_demo_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_starrocks_demo_available",
    "starrocks_demo_get_info",
    "starrocks_demo_memory_add",
    "starrocks_demo_memory_search",
    "starrocks_demo_run",
]
