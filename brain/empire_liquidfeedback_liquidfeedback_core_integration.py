"""liquidfeedback-core integration for OKTIMAS (5110/550) — civic-tech.

Upstream : https://github.com/liquidfeedback/liquidfeedback-core
License  : unverified
Tier     : native-offline
Ops      : demo | civic_plan | participation_check | community_budget

What OKTIMAS does with it: Liquidfeedback-core (liquidfeedback) — participation platform plans, integrity checks and community capacity budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5110, 'slug': 'liquidfeedback/liquidfeedback-core', 'name': 'liquidfeedback-core', 'license': 'unverified', 'domain': 'civic-tech', 'summary': 'Liquidfeedback-core (liquidfeedback) — participation platform plans, integrity checks and community capacity budgets.', 'link_status': 'missing', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_liquidfeedback_liquidfeedback_core_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def liquidfeedback_liquidfeedback_core_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def liquidfeedback_liquidfeedback_core_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def liquidfeedback_liquidfeedback_core_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def liquidfeedback_liquidfeedback_core_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_liquidfeedback_liquidfeedback_core_available",
    "liquidfeedback_liquidfeedback_core_get_info",
    "liquidfeedback_liquidfeedback_core_memory_add",
    "liquidfeedback_liquidfeedback_core_memory_search",
    "liquidfeedback_liquidfeedback_core_run",
]
