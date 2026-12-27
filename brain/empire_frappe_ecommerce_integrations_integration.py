"""ecommerce_integrations integration for OKTIMAS (6262/550) — e-commerce.

Upstream : https://github.com/frappe/ecommerce_integrations
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | store_plan | store_catalog_check | store_budget

What OKTIMAS does with it: ecommerce_integrations (frappe) — store plan, catalog check and order/checkout budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6262, 'slug': 'frappe/ecommerce_integrations', 'name': 'ecommerce_integrations', 'license': 'GPL-3.0', 'domain': 'e-commerce', 'summary': 'ecommerce_integrations (frappe) — store plan, catalog check and order/checkout budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_frappe_ecommerce_integrations_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def frappe_ecommerce_integrations_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def frappe_ecommerce_integrations_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def frappe_ecommerce_integrations_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def frappe_ecommerce_integrations_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_frappe_ecommerce_integrations_available",
    "frappe_ecommerce_integrations_get_info",
    "frappe_ecommerce_integrations_memory_add",
    "frappe_ecommerce_integrations_memory_search",
    "frappe_ecommerce_integrations_run",
]
