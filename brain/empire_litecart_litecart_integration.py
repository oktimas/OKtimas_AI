"""litecart integration for OKTIMAS (4290/550) — ecommerce-forms.

Upstream : https://github.com/litecart/litecart
License  : unverified
Tier     : native-offline
Ops      : demo | shop_plan | form_check | order_budget

What OKTIMAS does with it: litecart (litecart) — catalog/checkout plans, form-schema checks and order budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4290, 'slug': 'litecart/litecart', 'name': 'litecart', 'license': 'unverified', 'domain': 'ecommerce-forms', 'summary': 'litecart (litecart) — catalog/checkout plans, form-schema checks and order budgets.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_litecart_litecart_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def litecart_litecart_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def litecart_litecart_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def litecart_litecart_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def litecart_litecart_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_litecart_litecart_available",
    "litecart_litecart_get_info",
    "litecart_litecart_memory_add",
    "litecart_litecart_memory_search",
    "litecart_litecart_run",
]
