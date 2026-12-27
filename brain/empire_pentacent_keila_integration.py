"""keila integration for OKTIMAS (6064/550) — email-marketing.

Upstream : https://github.com/pentacent/keila
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | campaign_plan | list_hygiene | send_budget | deliverability_check

What OKTIMAS does with it: keila (pentacent) — campaign plan, list hygiene, send budget and deliverability check.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6064, 'slug': 'pentacent/keila', 'name': 'keila', 'license': 'AGPL-3.0', 'domain': 'email-marketing', 'summary': 'keila (pentacent) — campaign plan, list hygiene, send budget and deliverability check.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'matched signature phrases: gnu affero general public license, version 3'}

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


def is_pentacent_keila_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pentacent_keila_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pentacent_keila_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pentacent_keila_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pentacent_keila_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_pentacent_keila_available",
    "pentacent_keila_get_info",
    "pentacent_keila_memory_add",
    "pentacent_keila_memory_search",
    "pentacent_keila_run",
]
