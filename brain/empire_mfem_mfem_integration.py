"""MFEM integration for OKTIMAS (1684/550) — sparse-solver.

Upstream : https://github.com/mfem/mfem
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | solver_plan | precond_plan | sparsity_check | fill_estimate

What OKTIMAS does with it: Modular finite-element library with high-order spaces.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1684, 'slug': 'mfem/mfem', 'name': 'MFEM', 'license': 'BSD-3-Clause', 'domain': 'sparse-solver', 'summary': 'Modular finite-element library with high-order spaces.', 'extra_ops': ['solver_plan', 'precond_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE)'}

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


def is_mfem_mfem_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mfem_mfem_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mfem_mfem_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mfem_mfem_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mfem_mfem_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mfem_mfem_available",
    "mfem_mfem_get_info",
    "mfem_mfem_memory_add",
    "mfem_mfem_memory_search",
    "mfem_mfem_run",
]
