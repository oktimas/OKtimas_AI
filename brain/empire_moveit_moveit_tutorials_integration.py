"""moveit_tutorials integration for OKTIMAS (8228/550) — robotics-middleware.

Upstream : https://github.com/moveit/moveit_tutorials
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | ros_graph_plan | qos_profile | tf_tree_check | launch_plan

What OKTIMAS does with it: moveit_tutorials (moveit) — ROS graph plan, QoS profile and launch plan.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8228, 'slug': 'moveit/moveit_tutorials', 'name': 'moveit_tutorials', 'license': 'BSD-3-Clause', 'domain': 'robotics-middleware', 'summary': 'moveit_tutorials (moveit) — ROS graph plan, QoS profile and launch plan.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE.txt)'}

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


def is_moveit_moveit_tutorials_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def moveit_moveit_tutorials_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def moveit_moveit_tutorials_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def moveit_moveit_tutorials_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def moveit_moveit_tutorials_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_moveit_moveit_tutorials_available",
    "moveit_moveit_tutorials_get_info",
    "moveit_moveit_tutorials_memory_add",
    "moveit_moveit_tutorials_memory_search",
    "moveit_moveit_tutorials_run",
]
