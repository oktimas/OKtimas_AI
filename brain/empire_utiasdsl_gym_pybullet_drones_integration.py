"""gym-pybullet-drones integration for OKTIMAS (2213/550) — simulation.

Upstream : https://github.com/utiasdsl/gym-pybullet-drones
License  : MIT
Tier     : native-offline
Ops      : demo | abm_spec | queue_stats | ode_solve | sim_experiment

What OKTIMAS does with it: Quadcopter RL environments built on PyBullet.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2213, 'slug': 'utiasdsl/gym-pybullet-drones', 'name': 'gym-pybullet-drones', 'license': 'MIT', 'domain': 'simulation', 'summary': 'Quadcopter RL environments built on PyBullet.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_utiasdsl_gym_pybullet_drones_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def utiasdsl_gym_pybullet_drones_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def utiasdsl_gym_pybullet_drones_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def utiasdsl_gym_pybullet_drones_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def utiasdsl_gym_pybullet_drones_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_utiasdsl_gym_pybullet_drones_available",
    "utiasdsl_gym_pybullet_drones_get_info",
    "utiasdsl_gym_pybullet_drones_memory_add",
    "utiasdsl_gym_pybullet_drones_memory_search",
    "utiasdsl_gym_pybullet_drones_run",
]
