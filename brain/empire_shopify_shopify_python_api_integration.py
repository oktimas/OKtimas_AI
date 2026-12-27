"""shopify python api integration for OKTIMAS (3393/550) — general.

Upstream : https://github.com/Shopify/shopify_python_api
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | compress

What OKTIMAS does with it: ShopifyAPI library allows Python developers to programmatically access the admin section of stores

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3393, 'slug': 'Shopify/shopify_python_api', 'name': 'shopify python api', 'license': 'MIT', 'domain': 'general', 'summary': 'ShopifyAPI library allows Python developers to programmatically access the admin section of stores', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_shopify_shopify_python_api_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def shopify_shopify_python_api_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def shopify_shopify_python_api_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def shopify_shopify_python_api_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def shopify_shopify_python_api_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_shopify_shopify_python_api_available",
    "shopify_shopify_python_api_get_info",
    "shopify_shopify_python_api_memory_add",
    "shopify_shopify_python_api_memory_search",
    "shopify_shopify_python_api_run",
]
