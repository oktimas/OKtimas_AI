"""SLEPc integration for OKTIMAS (5143/550) — sparse-solver.

Upstream : https://github.com/slepc/slepc
License  : BSD-2-Clause
Tier     : native-offline
Ops      : demo | solver_plan | precond_plan | sparsity_check | fill_estimate

What OKTIMAS does with it: SLEPc (slepc) — direct/iterative solver choice, preconditioner budget, sparsity audit and fill-in estimate.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5143, 'slug': 'slepc/slepc', 'name': 'SLEPc', 'license': 'BSD-2-Clause', 'domain': 'sparse-solver', 'summary': 'SLEPc (slepc) — direct/iterative solver choice, preconditioner budget, sparsity audit and fill-in estimate.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-2-Clause (read from LICENSE.md)'}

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


def is_slepc_slepc_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def slepc_slepc_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def slepc_slepc_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def slepc_slepc_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def slepc_slepc_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_slepc_slepc_available",
    "slepc_slepc_get_info",
    "slepc_slepc_memory_add",
    "slepc_slepc_memory_search",
    "slepc_slepc_run",
]
