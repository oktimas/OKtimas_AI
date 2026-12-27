"""Trilinos integration for OKTIMAS (1685/550) — sparse-solver.

Upstream : https://github.com/trilinos/Trilinos
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | precond_plan | solver_plan | sparsity_check | fill_estimate

What OKTIMAS does with it: Suite of scalable scientific solvers and preconditioners.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1685, 'slug': 'trilinos/Trilinos', 'name': 'Trilinos', 'license': 'BSD-3-Clause', 'domain': 'sparse-solver', 'summary': 'Suite of scalable scientific solvers and preconditioners.', 'extra_ops': ['precond_plan', 'solver_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE)'}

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


def is_trilinos_trilinos_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def trilinos_trilinos_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def trilinos_trilinos_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def trilinos_trilinos_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def trilinos_trilinos_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_trilinos_trilinos_available",
    "trilinos_trilinos_get_info",
    "trilinos_trilinos_memory_add",
    "trilinos_trilinos_memory_search",
    "trilinos_trilinos_run",
]
