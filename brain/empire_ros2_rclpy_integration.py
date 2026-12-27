"""rclpy integration for OKTIMAS (8226/550) — robotics-middleware.

Upstream : https://github.com/ros2/rclpy
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | ros_graph_plan | qos_profile | tf_tree_check | launch_plan

What OKTIMAS does with it: rclpy (ros2) — ROS graph plan, QoS profile, TF tree check and launch plan.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8226, 'slug': 'ros2/rclpy', 'name': 'rclpy', 'license': 'Apache-2.0', 'domain': 'robotics-middleware', 'summary': 'rclpy (ros2) — ROS graph plan, QoS profile, TF tree check and launch plan.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_ros2_rclpy_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ros2_rclpy_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ros2_rclpy_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ros2_rclpy_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ros2_rclpy_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ros2_rclpy_available",
    "ros2_rclpy_get_info",
    "ros2_rclpy_memory_add",
    "ros2_rclpy_memory_search",
    "ros2_rclpy_run",
]
