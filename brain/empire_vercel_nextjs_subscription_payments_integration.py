"""nextjs-subscription-payments integration for OKTIMAS (8065/550) — web-framework.

Upstream : https://github.com/vercel/nextjs-subscription-payments
License  : MIT
Tier     : native-offline
Ops      : demo | web_plan | route_check | web_budget

What OKTIMAS does with it: nextjs-subscription-payments (vercel) — app plan, route/build check and bundle budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8065, 'slug': 'vercel/nextjs-subscription-payments', 'name': 'nextjs-subscription-payments', 'license': 'MIT', 'domain': 'web-framework', 'summary': 'nextjs-subscription-payments (vercel) — app plan, route/build check and bundle budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_vercel_nextjs_subscription_payments_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def vercel_nextjs_subscription_payments_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def vercel_nextjs_subscription_payments_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def vercel_nextjs_subscription_payments_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def vercel_nextjs_subscription_payments_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_vercel_nextjs_subscription_payments_available",
    "vercel_nextjs_subscription_payments_get_info",
    "vercel_nextjs_subscription_payments_memory_add",
    "vercel_nextjs_subscription_payments_memory_search",
    "vercel_nextjs_subscription_payments_run",
]
