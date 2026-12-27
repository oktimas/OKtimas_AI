"""aiocoap integration for OKTIMAS (5389/550) — messaging.

Upstream : https://github.com/chrysn/aiocoap
License  : unverified
Tier     : native-offline
Ops      : demo | topology_plan | delivery_plan

What OKTIMAS does with it: Aiocoap (chrysn) — topology planning, delivery guarantees and broker budget checks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5389, 'slug': 'chrysn/aiocoap', 'name': 'aiocoap', 'license': 'unverified', 'domain': 'messaging', 'summary': 'Aiocoap (chrysn) — topology planning, delivery guarantees and broker budget checks.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_chrysn_aiocoap_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def chrysn_aiocoap_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def chrysn_aiocoap_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def chrysn_aiocoap_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def chrysn_aiocoap_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_chrysn_aiocoap_available",
    "chrysn_aiocoap_get_info",
    "chrysn_aiocoap_memory_add",
    "chrysn_aiocoap_memory_search",
    "chrysn_aiocoap_run",
]
