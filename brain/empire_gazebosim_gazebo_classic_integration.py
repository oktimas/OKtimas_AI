"""gazebo classic integration for OKTIMAS (3139/550) — simulation.

Upstream : https://github.com/gazebosim/gazebo-classic
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | abm_spec | queue_stats | ode_solve | sim_experiment

What OKTIMAS does with it: Gazebo Classic robot simulator with physics, sensors and ROS integration

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3139, 'slug': 'gazebosim/gazebo-classic', 'name': 'gazebo classic', 'license': 'Apache-2.0', 'domain': 'simulation', 'summary': 'Gazebo Classic robot simulator with physics, sensors and ROS integration', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_gazebosim_gazebo_classic_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def gazebosim_gazebo_classic_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def gazebosim_gazebo_classic_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def gazebosim_gazebo_classic_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def gazebosim_gazebo_classic_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_gazebosim_gazebo_classic_available",
    "gazebosim_gazebo_classic_get_info",
    "gazebosim_gazebo_classic_memory_add",
    "gazebosim_gazebo_classic_memory_search",
    "gazebosim_gazebo_classic_run",
]
