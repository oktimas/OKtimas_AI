"""Psi4 integration for OKTIMAS (1691/550) — quantum-chemistry.

Upstream : https://github.com/psi4/psi4
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | qchem_plan | scf_budget | basis_check

What OKTIMAS does with it: Ab-initio quantum-chemistry package with a Python API.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1691, 'slug': 'psi4/psi4', 'name': 'Psi4', 'license': 'GPL-3.0', 'domain': 'quantum-chemistry', 'summary': 'Ab-initio quantum-chemistry package with a Python API.', 'extra_ops': ['qchem_plan', 'scf_budget'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from COPYING)'}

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


def is_psi4_psi4_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def psi4_psi4_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def psi4_psi4_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def psi4_psi4_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def psi4_psi4_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_psi4_psi4_available",
    "psi4_psi4_get_info",
    "psi4_psi4_memory_add",
    "psi4_psi4_memory_search",
    "psi4_psi4_run",
]
