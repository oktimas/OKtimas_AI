"""FEniCSx DOLFINx integration for OKTIMAS (1680/550) — sparse-solver.

Upstream : https://github.com/FEniCS/dolfinx
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | solver_plan | fill_estimate | precond_plan | sparsity_check

What OKTIMAS does with it: FEM solver front-end with automatic form compilation.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1680, 'slug': 'FEniCS/dolfinx', 'name': 'FEniCSx DOLFINx', 'license': 'GPL-3.0', 'domain': 'sparse-solver', 'summary': 'FEM solver front-end with automatic form compilation.', 'extra_ops': ['solver_plan', 'fill_estimate'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from COPYING)'}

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


def is_fenics_dolfinx_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def fenics_dolfinx_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def fenics_dolfinx_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def fenics_dolfinx_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def fenics_dolfinx_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_fenics_dolfinx_available",
    "fenics_dolfinx_get_info",
    "fenics_dolfinx_memory_add",
    "fenics_dolfinx_memory_search",
    "fenics_dolfinx_run",
]
