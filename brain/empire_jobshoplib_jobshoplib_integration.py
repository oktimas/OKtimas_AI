"""jobshoplib integration for OKTIMAS (4681/550) — optimization.

Upstream : https://github.com/jobshoplib/jobshoplib
License  : unverified
Tier     : native-offline
Ops      : demo | opt_space | lp_solve_plan | pareto_front | constraint_budget

What OKTIMAS does with it: Jobshoplib (jobshoplib) — solver/mip planning, LP-vs-CP selection, Pareto budgets and constraint checks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4681, 'slug': 'jobshoplib/jobshoplib', 'name': 'jobshoplib', 'license': 'unverified', 'domain': 'optimization', 'summary': 'Jobshoplib (jobshoplib) — solver/mip planning, LP-vs-CP selection, Pareto budgets and constraint checks.', 'link_status': 'missing', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_jobshoplib_jobshoplib_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jobshoplib_jobshoplib_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jobshoplib_jobshoplib_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jobshoplib_jobshoplib_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jobshoplib_jobshoplib_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jobshoplib_jobshoplib_available",
    "jobshoplib_jobshoplib_get_info",
    "jobshoplib_jobshoplib_memory_add",
    "jobshoplib_jobshoplib_memory_search",
    "jobshoplib_jobshoplib_run",
]
