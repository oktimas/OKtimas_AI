"""countly-server integration for OKTIMAS (7889/550) — analytics.

Upstream : https://github.com/Countly/countly-server
License  : unverified
Tier     : native-offline
Ops      : demo | event_plan | funnel_analysis | attribution_plan

What OKTIMAS does with it: Countly-server (Countly) — event plans, funnel analysis and attribution plans.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7889, 'slug': 'Countly/countly-server', 'name': 'countly-server', 'license': 'unverified', 'domain': 'analytics', 'summary': 'Countly-server (Countly) — event plans, funnel analysis and attribution plans.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: LICENSE file present but not recognised (LICENSE)'}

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


def is_countly_countly_server_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def countly_countly_server_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def countly_countly_server_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def countly_countly_server_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def countly_countly_server_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_countly_countly_server_available",
    "countly_countly_server_get_info",
    "countly_countly_server_memory_add",
    "countly_countly_server_memory_search",
    "countly_countly_server_run",
]
