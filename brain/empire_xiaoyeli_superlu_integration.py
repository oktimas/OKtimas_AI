"""SuperLU integration for OKTIMAS (5154/550) — sparse-solver.

Upstream : https://github.com/xiaoyeli/superlu
License  : unverified
Tier     : native-offline
Ops      : demo | solver_plan | precond_plan | sparsity_check | fill_estimate

What OKTIMAS does with it: SuperLU (xiaoyeli) — direct/iterative solver choice, preconditioner budget, sparsity audit and fill-in estimate.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5154, 'slug': 'xiaoyeli/superlu', 'name': 'SuperLU', 'license': 'unverified', 'domain': 'sparse-solver', 'summary': 'SuperLU (xiaoyeli) — direct/iterative solver choice, preconditioner budget, sparsity audit and fill-in estimate.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_xiaoyeli_superlu_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def xiaoyeli_superlu_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def xiaoyeli_superlu_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def xiaoyeli_superlu_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def xiaoyeli_superlu_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_xiaoyeli_superlu_available",
    "xiaoyeli_superlu_get_info",
    "xiaoyeli_superlu_memory_add",
    "xiaoyeli_superlu_memory_search",
    "xiaoyeli_superlu_run",
]
