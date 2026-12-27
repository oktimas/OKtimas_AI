"""mailcow-dockerized integration for OKTIMAS (5964/550) — email-marketing.

Upstream : https://github.com/mailcow/mailcow-dockerized
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | campaign_plan | list_hygiene | send_budget | deliverability_check

What OKTIMAS does with it: mailcow-dockerized (mailcow) — campaign plan, list hygiene, send budget and deliverability check.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5964, 'slug': 'mailcow/mailcow-dockerized', 'name': 'mailcow-dockerized', 'license': 'GPL-3.0', 'domain': 'email-marketing', 'summary': 'mailcow-dockerized (mailcow) — campaign plan, list hygiene, send budget and deliverability check.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_mailcow_mailcow_dockerized_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mailcow_mailcow_dockerized_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mailcow_mailcow_dockerized_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mailcow_mailcow_dockerized_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mailcow_mailcow_dockerized_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mailcow_mailcow_dockerized_available",
    "mailcow_mailcow_dockerized_get_info",
    "mailcow_mailcow_dockerized_memory_add",
    "mailcow_mailcow_dockerized_memory_search",
    "mailcow_mailcow_dockerized_run",
]
