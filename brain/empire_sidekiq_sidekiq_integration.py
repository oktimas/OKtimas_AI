"""Sidekiq integration for OKTIMAS (1027/550) — scheduling.

Upstream : https://github.com/sidekiq/sidekiq
License  : unverified
Tier     : native-offline
Ops      : demo | queue_plan | retry_policy | cron_check | schedule_plan

What OKTIMAS does with it: Ruby background job framework with retries and scheduling.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1027, 'slug': 'sidekiq/sidekiq', 'name': 'Sidekiq', 'license': 'unverified', 'domain': 'scheduling', 'summary': 'Ruby background job framework with retries and scheduling.', 'extra_ops': ['queue_plan', 'retry_policy'], 'link_status': 'unchecked', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_sidekiq_sidekiq_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def sidekiq_sidekiq_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def sidekiq_sidekiq_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def sidekiq_sidekiq_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def sidekiq_sidekiq_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_sidekiq_sidekiq_available",
    "sidekiq_sidekiq_get_info",
    "sidekiq_sidekiq_memory_add",
    "sidekiq_sidekiq_memory_search",
    "sidekiq_sidekiq_run",
]
