"""Thunderbolt integration for OKTIMAS (2757/550) — ai-gateway.

Upstream : https://github.com/thunderbird/thunderbolt
License  : MPL-2.0
Tier     : native-offline
Ops      : demo | proxy_plan | route_model | fallback_plan | cost_estimate | gateway_rate_plan

What OKTIMAS does with it: AI assistant you control: choose your models, own your data, avoid vendor lock-in.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2757, 'slug': 'thunderbird/thunderbolt', 'name': 'Thunderbolt', 'license': 'MPL-2.0', 'domain': 'ai-gateway', 'summary': 'AI assistant you control: choose your models, own your data, avoid vendor lock-in.', 'extra_ops': ['proxy_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Mozilla Public License 2.0'}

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


def is_thunderbird_thunderbolt_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def thunderbird_thunderbolt_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def thunderbird_thunderbolt_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def thunderbird_thunderbolt_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def thunderbird_thunderbolt_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_thunderbird_thunderbolt_available",
    "thunderbird_thunderbolt_get_info",
    "thunderbird_thunderbolt_memory_add",
    "thunderbird_thunderbolt_memory_search",
    "thunderbird_thunderbolt_run",
]
