"""ALF integration for OKTIMAS (3776/550) — quantum-manybody.

Upstream : https://github.com/ALF-Project/ALF
License  : unverified
Tier     : native-offline
Ops      : demo | manybody_plan | bond_budget | manybody_check

What OKTIMAS does with it: ALF (ALF-Project) — many-body calculation plans, bond-dimension budgets and model checks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3776, 'slug': 'ALF-Project/ALF', 'name': 'ALF', 'license': 'unverified', 'domain': 'quantum-manybody', 'summary': 'ALF (ALF-Project) — many-body calculation plans, bond-dimension budgets and model checks.', 'link_status': 'missing', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_alf_project_alf_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def alf_project_alf_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def alf_project_alf_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def alf_project_alf_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def alf_project_alf_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_alf_project_alf_available",
    "alf_project_alf_get_info",
    "alf_project_alf_memory_add",
    "alf_project_alf_memory_search",
    "alf_project_alf_run",
]
