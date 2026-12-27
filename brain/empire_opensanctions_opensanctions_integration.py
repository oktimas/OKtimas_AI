"""opensanctions integration for OKTIMAS (3396/550) — aml-kyc.

Upstream : https://github.com/opensanctions/opensanctions
License  : MIT
Tier     : native-offline
Ops      : demo | sanctions_match | entity_risk_score | transaction_monitor

What OKTIMAS does with it: An open database of international sanctions data, persons of interest and politically exposed persons

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3396, 'slug': 'opensanctions/opensanctions', 'name': 'opensanctions', 'license': 'MIT', 'domain': 'aml-kyc', 'summary': 'An open database of international sanctions data, persons of interest and politically exposed persons', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_opensanctions_opensanctions_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def opensanctions_opensanctions_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def opensanctions_opensanctions_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def opensanctions_opensanctions_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def opensanctions_opensanctions_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_opensanctions_opensanctions_available",
    "opensanctions_opensanctions_get_info",
    "opensanctions_opensanctions_memory_add",
    "opensanctions_opensanctions_memory_search",
    "opensanctions_opensanctions_run",
]
