"""Robot Control Stack integration for OKTIMAS (6375/550) — rl-environment.

Upstream : https://github.com/RobotControlStack/robot-control-stack
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: A lean, ROS-free sim-to-real framework for training and deploying Vision-Language-Action (VLA) models and RL agents. Native MuJoCo Gymnasium wrappers with synchronous execution for Franka, UR5e, xArm, SO101, YAM and Rizon.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6375, 'slug': 'RobotControlStack/robot-control-stack', 'name': 'Robot Control Stack', 'license': 'Apache-2.0', 'domain': 'rl-environment', 'summary': 'A lean, ROS-free sim-to-real framework for training and deploying Vision-Language-Action (VLA) models and RL agents. Native MuJoCo Gymnasium wrappers with synchronous execution for Franka, UR5e, xArm, SO101, YAM and Rizon.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_robotcontrolstack_robot_control_stack_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def robotcontrolstack_robot_control_stack_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def robotcontrolstack_robot_control_stack_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def robotcontrolstack_robot_control_stack_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def robotcontrolstack_robot_control_stack_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_robotcontrolstack_robot_control_stack_available",
    "robotcontrolstack_robot_control_stack_get_info",
    "robotcontrolstack_robot_control_stack_memory_add",
    "robotcontrolstack_robot_control_stack_memory_search",
    "robotcontrolstack_robot_control_stack_run",
]
