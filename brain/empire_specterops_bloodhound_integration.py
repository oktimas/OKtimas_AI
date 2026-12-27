"""BloodHound integration for OKTIMAS (922/550) — security-ops.

Upstream : https://github.com/SpecterOps/BloodHound
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | attack_map | finding_triage | ioc_extract | engagement_plan | detonation_plan

What OKTIMAS does with it: Active Directory attack-path mapping and visual analysis.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 922, 'slug': 'SpecterOps/BloodHound', 'name': 'BloodHound', 'license': 'Apache-2.0', 'domain': 'security-ops', 'summary': 'Active Directory attack-path mapping and visual analysis.', 'extra_ops': ['attack_map', 'finding_triage'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_specterops_bloodhound_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def specterops_bloodhound_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def specterops_bloodhound_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def specterops_bloodhound_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def specterops_bloodhound_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_specterops_bloodhound_available",
    "specterops_bloodhound_get_info",
    "specterops_bloodhound_memory_add",
    "specterops_bloodhound_memory_search",
    "specterops_bloodhound_run",
]
