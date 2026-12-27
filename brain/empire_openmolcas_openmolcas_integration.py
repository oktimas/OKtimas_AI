"""OpenMolcas integration for OKTIMAS (5251/550) — quantum-chemistry.

Upstream : https://github.com/OpenMolcas/OpenMolcas
License  : unverified
Tier     : native-offline
Ops      : demo | qchem_plan | basis_check | scf_budget

What OKTIMAS does with it: OpenMolcas (OpenMolcas) — electronic-structure planning, basis-set checks and SCF cost budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5251, 'slug': 'OpenMolcas/OpenMolcas', 'name': 'OpenMolcas', 'license': 'unverified', 'domain': 'quantum-chemistry', 'summary': 'OpenMolcas (OpenMolcas) — electronic-structure planning, basis-set checks and SCF cost budgets.', 'link_status': 'missing', 'canonical_url': 'https://gitlab.com/Molcas/OpenMolcas', 'license_verified': False, 'license_detail': 'unavailable: GitHub API 404 — repo missing or renamed'}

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
"canonical_url": SPEC["canonical_url"],}


def is_openmolcas_openmolcas_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def openmolcas_openmolcas_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def openmolcas_openmolcas_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def openmolcas_openmolcas_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def openmolcas_openmolcas_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_openmolcas_openmolcas_available",
    "openmolcas_openmolcas_get_info",
    "openmolcas_openmolcas_memory_add",
    "openmolcas_openmolcas_memory_search",
    "openmolcas_openmolcas_run",
]
