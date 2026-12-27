"""openmc integration for OKTIMAS (8339/550) — simulation.

Upstream : https://github.com/openmc-dev/openmc
License  : MIT
Tier     : native-offline
Ops      : demo | abm_spec | queue_stats | ode_solve | sim_experiment

What OKTIMAS does with it: openmc (openmc-dev) — solver plan, timestep/stability check and resource budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8339, 'slug': 'openmc-dev/openmc', 'name': 'openmc', 'license': 'MIT', 'domain': 'simulation', 'summary': 'openmc (openmc-dev) — solver plan, timestep/stability check and resource budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_openmc_dev_openmc_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def openmc_dev_openmc_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def openmc_dev_openmc_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def openmc_dev_openmc_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def openmc_dev_openmc_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_openmc_dev_openmc_available",
    "openmc_dev_openmc_get_info",
    "openmc_dev_openmc_memory_add",
    "openmc_dev_openmc_memory_search",
    "openmc_dev_openmc_run",
]
