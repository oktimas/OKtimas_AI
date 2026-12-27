"""vercel/commerce-demo integration for OKTIMAS (6911/550) — e-commerce.

Upstream : https://github.com/vercel/commerce
License  : unverified
Tier     : native-offline
Ops      : demo | store_plan | store_catalog_check | store_budget

What OKTIMAS does with it: Commerce Demo (vercel) — storefront plans, catalog/checkout checks and bundle budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6911, 'slug': 'vercel/commerce', 'name': 'vercel/commerce-demo', 'license': 'unverified', 'domain': 'e-commerce', 'summary': 'Commerce Demo (vercel) — storefront plans, catalog/checkout checks and bundle budgets.', 'link_status': 'archived', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_vercel_commerce_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def vercel_commerce_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def vercel_commerce_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def vercel_commerce_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def vercel_commerce_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_vercel_commerce_available",
    "vercel_commerce_get_info",
    "vercel_commerce_memory_add",
    "vercel_commerce_memory_search",
    "vercel_commerce_run",
]
