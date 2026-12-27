"""ftw-daily integration for OKTIMAS (6277/550) — e-commerce.

Upstream : https://github.com/sharetribe/ftw-daily
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | store_plan | store_catalog_check | store_budget

What OKTIMAS does with it: ftw-daily (sharetribe) — store plan, catalog check and order/checkout budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6277, 'slug': 'sharetribe/ftw-daily', 'name': 'ftw-daily', 'license': 'Apache-2.0', 'domain': 'e-commerce', 'summary': 'ftw-daily (sharetribe) — store plan, catalog check and order/checkout budget.', 'link_status': 'archived', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_sharetribe_ftw_daily_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def sharetribe_ftw_daily_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def sharetribe_ftw_daily_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def sharetribe_ftw_daily_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def sharetribe_ftw_daily_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_sharetribe_ftw_daily_available",
    "sharetribe_ftw_daily_get_info",
    "sharetribe_ftw_daily_memory_add",
    "sharetribe_ftw_daily_memory_search",
    "sharetribe_ftw_daily_run",
]
