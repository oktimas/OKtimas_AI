"""Mailcheap integration for OKTIMAS (382 · marclou/mailcheap) — email-marketing.

Upstream : https://github.com/marclou/mailcheap
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | campaign_plan | list_hygiene | send_budget | deliverability_check

What OKTIMAS does with it: Newsletters where you pay for the emails you send, not for dormant subscribers, at a fraction of the price of beehiiv and the like. Open source: self-host it, or use mailcheap.ai. — campaign plans, list hygiene and deliverability checks.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'marclou/mailcheap', 'name': 'Mailcheap', 'license': 'AGPL-3.0', 'domain': 'email-marketing', 'summary': 'Newsletters where you pay for the emails you send, not for dormant subscribers, at a fraction of the price of beehiiv and the like. Open source: self-host it, or use mailcheap.ai. — campaign plans, list hygiene and deliverability checks.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0', 'link_status': 'ok', 'user_num': 382, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/marclou/mailcheap', 'stars': 1852, 'language': 'JavaScript', 'size_kb': 8339, 'default_branch': 'main', 'pushed_at': '2026-12-20T08:22:12Z', 'archived': False, 'w2': True, 'num': 10706}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_marclou_mailcheap_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def marclou_mailcheap_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def marclou_mailcheap_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def marclou_mailcheap_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def marclou_mailcheap_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_marclou_mailcheap_available", "marclou_mailcheap_get_info",
    "marclou_mailcheap_memory_add", "marclou_mailcheap_memory_search", "marclou_mailcheap_run",
]
