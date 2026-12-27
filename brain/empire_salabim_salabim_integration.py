"""Salabim integration for OKTIMAS (847/550) — simulation.

Upstream : https://github.com/salabim/salabim
License  : unverified
Tier     : native-offline
Ops      : demo | queue_stats | abm_spec | ode_solve | sim_experiment

What OKTIMAS does with it: Discrete-event simulation with animation and process descriptions.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 847, 'slug': 'salabim/salabim', 'name': 'Salabim', 'license': 'unverified', 'domain': 'simulation', 'summary': 'Discrete-event simulation with animation and process descriptions.', 'extra_ops': ['queue_stats'], 'link_status': 'unchecked', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_salabim_salabim_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def salabim_salabim_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def salabim_salabim_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def salabim_salabim_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def salabim_salabim_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_salabim_salabim_available",
    "salabim_salabim_get_info",
    "salabim_salabim_memory_add",
    "salabim_salabim_memory_search",
    "salabim_salabim_run",
]
