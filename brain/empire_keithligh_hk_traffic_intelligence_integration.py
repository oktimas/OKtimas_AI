"""Hk Traffic Intelligence integration for OKTIMAS (7026/550) — long-context.

Upstream : https://github.com/keithligh/hk-traffic-intelligence
License  : MIT
Tier     : native-offline
Ops      : demo | long_context_probe | chunk | compress

What OKTIMAS does with it: A live Hong Kong smart-city dashboard on public APIs. Harbour crossing minutes, strategic-road speed, street cameras, works, incidents, eight land control points, and Observatory warnings, drawn as one map. Traditional Chinese and English.…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7026, 'slug': 'keithligh/hk-traffic-intelligence', 'name': 'Hk Traffic Intelligence', 'license': 'MIT', 'domain': 'long-context', 'summary': 'A live Hong Kong smart-city dashboard on public APIs. Harbour crossing minutes, strategic-road speed, street cameras, works, incidents, eight land control points, and Observatory warnings, drawn as one map. Traditional Chinese and English.…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_keithligh_hk_traffic_intelligence_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def keithligh_hk_traffic_intelligence_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def keithligh_hk_traffic_intelligence_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def keithligh_hk_traffic_intelligence_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def keithligh_hk_traffic_intelligence_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_keithligh_hk_traffic_intelligence_available",
    "keithligh_hk_traffic_intelligence_get_info",
    "keithligh_hk_traffic_intelligence_memory_add",
    "keithligh_hk_traffic_intelligence_memory_search",
    "keithligh_hk_traffic_intelligence_run",
]
