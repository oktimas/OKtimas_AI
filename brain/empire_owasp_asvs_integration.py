"""OWASP ASVS integration for OKTIMAS (1626/550) — security-ops.

Upstream : https://github.com/OWASP/ASVS
License  : unverified
Tier     : native-offline
Ops      : demo | finding_triage | attack_map | ioc_extract | engagement_plan | detonation_plan

What OKTIMAS does with it: Application security verification standard with testable levels.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1626, 'slug': 'OWASP/ASVS', 'name': 'OWASP ASVS', 'license': 'unverified', 'domain': 'security-ops', 'summary': 'Application security verification standard with testable levels.', 'extra_ops': ['finding_triage', 'attack_map'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_owasp_asvs_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def owasp_asvs_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def owasp_asvs_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def owasp_asvs_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def owasp_asvs_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_owasp_asvs_available",
    "owasp_asvs_get_info",
    "owasp_asvs_memory_add",
    "owasp_asvs_memory_search",
    "owasp_asvs_run",
]
