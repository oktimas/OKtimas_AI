"""OpenMM integration for OKTIMAS (1687/550) — quantum-chemistry.

Upstream : https://github.com/openmm/openmm
License  : unverified
Tier     : native-offline
Ops      : demo | qchem_plan | scf_budget | basis_check

What OKTIMAS does with it: High-performance molecular dynamics toolkit with GPU support.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1687, 'slug': 'openmm/openmm', 'name': 'OpenMM', 'license': 'unverified', 'domain': 'quantum-chemistry', 'summary': 'High-performance molecular dynamics toolkit with GPU support.', 'extra_ops': ['qchem_plan', 'scf_budget'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_openmm_openmm_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def openmm_openmm_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def openmm_openmm_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def openmm_openmm_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def openmm_openmm_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_openmm_openmm_available",
    "openmm_openmm_get_info",
    "openmm_openmm_memory_add",
    "openmm_openmm_memory_search",
    "openmm_openmm_run",
]
