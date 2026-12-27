"""FreshRSS integration for OKTIMAS (868/550) — feed-monitor.

Upstream : https://github.com/FreshRSS/FreshRSS
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | feed_parse | watch_plan | page_diff | archive_plan

What OKTIMAS does with it: FreshRSS: self-hosted RSS aggregator with filtering and API.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 868, 'slug': 'FreshRSS/FreshRSS', 'name': 'FreshRSS', 'license': 'AGPL-3.0', 'domain': 'feed-monitor', 'summary': 'FreshRSS: self-hosted RSS aggregator with filtering and API.', 'extra_ops': ['feed_parse', 'watch_plan'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE.txt)'}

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


def is_freshrss_freshrss_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def freshrss_freshrss_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def freshrss_freshrss_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def freshrss_freshrss_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def freshrss_freshrss_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_freshrss_freshrss_available",
    "freshrss_freshrss_get_info",
    "freshrss_freshrss_memory_add",
    "freshrss_freshrss_memory_search",
    "freshrss_freshrss_run",
]
