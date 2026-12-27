"""Rosa integration for OKTIMAS (497 · nasa-jpl/rosa) — robotics-middleware.

Upstream : https://github.com/nasa-jpl/rosa
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | ros_graph_plan | qos_profile | tf_tree_check | launch_plan

What OKTIMAS does with it: ROSA is an AI Agent designed to interact with ROS1- and ROS2-based robotics systems using natural language queries. ROSA helps robot developers inspect, diagnose, understand, and operate… — ROS graph plans, QoS checks and TF-tree checks.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'nasa-jpl/rosa', 'name': 'Rosa', 'license': 'Apache-2.0', 'domain': 'robotics-middleware', 'summary': 'ROSA is an AI Agent designed to interact with ROS1- and ROS2-based robotics systems using natural language queries. ROSA helps robot developers inspect, diagnose, understand, and operate… — ROS graph plans, QoS checks and TF-tree checks.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache License 2.0', 'link_status': 'ok', 'user_num': 497, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/nasa-jpl/rosa', 'stars': 1709, 'language': 'Python', 'size_kb': 306, 'default_branch': 'main', 'pushed_at': '2026-11-18T22:46:43Z', 'archived': False, 'w2': True, 'num': 10818}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_nasa_jpl_rosa_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def nasa_jpl_rosa_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def nasa_jpl_rosa_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def nasa_jpl_rosa_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def nasa_jpl_rosa_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_nasa_jpl_rosa_available", "nasa_jpl_rosa_get_info",
    "nasa_jpl_rosa_memory_add", "nasa_jpl_rosa_memory_search", "nasa_jpl_rosa_run",
]
