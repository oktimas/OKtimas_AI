"""Hangfire integration for OKTIMAS (1037/550) — scheduling.

Upstream : https://github.com/HangfireIO/Hangfire
License  : LGPL-3.0
Tier     : native-offline
Ops      : demo | queue_plan | retry_policy | cron_check | schedule_plan

What OKTIMAS does with it: Background job processing for .NET with retries and dashboards.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1037, 'slug': 'HangfireIO/Hangfire', 'name': 'Hangfire', 'license': 'LGPL-3.0', 'domain': 'scheduling', 'summary': 'Background job processing for .NET with retries and dashboards.', 'extra_ops': ['queue_plan', 'retry_policy'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'LGPL-3.0 (read from LICENSE.md)'}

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


def is_hangfireio_hangfire_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def hangfireio_hangfire_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def hangfireio_hangfire_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def hangfireio_hangfire_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def hangfireio_hangfire_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_hangfireio_hangfire_available",
    "hangfireio_hangfire_get_info",
    "hangfireio_hangfire_memory_add",
    "hangfireio_hangfire_memory_search",
    "hangfireio_hangfire_run",
]
