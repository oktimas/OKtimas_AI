"""stalwart integration for OKTIMAS (5965/550) — email-marketing.

Upstream : https://github.com/stalwartlabs/stalwart
License  : unverified
Tier     : native-offline
Ops      : demo | campaign_plan | list_hygiene | send_budget | deliverability_check

What OKTIMAS does with it: stalwart (stalwartlabs) — campaign plan, list hygiene, send budget and deliverability check.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5965, 'slug': 'stalwartlabs/stalwart', 'name': 'stalwart', 'license': 'unverified', 'domain': 'email-marketing', 'summary': 'stalwart (stalwartlabs) — campaign plan, list hygiene, send budget and deliverability check.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_stalwartlabs_stalwart_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def stalwartlabs_stalwart_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def stalwartlabs_stalwart_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def stalwartlabs_stalwart_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def stalwartlabs_stalwart_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_stalwartlabs_stalwart_available",
    "stalwartlabs_stalwart_get_info",
    "stalwartlabs_stalwart_memory_add",
    "stalwartlabs_stalwart_memory_search",
    "stalwartlabs_stalwart_run",
]
