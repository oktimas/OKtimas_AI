"""Dimensional integration for OKTIMAS (2754/550) — robotics-middleware.

Upstream : https://github.com/dimensionalOS/dimos
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | agent_spec | ros_graph_plan | qos_profile | tf_tree_check | launch_plan

What OKTIMAS does with it: Agentic operating system for physical space: command humanoids, quadrupeds, drones and other hardware in natural language.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2754, 'slug': 'dimensionalOS/dimos', 'name': 'Dimensional', 'license': 'Apache-2.0', 'domain': 'robotics-middleware', 'summary': 'Agentic operating system for physical space: command humanoids, quadrupeds, drones and other hardware in natural language.', 'extra_ops': ['agent_spec'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_dimensionalos_dimos_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def dimensionalos_dimos_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def dimensionalos_dimos_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def dimensionalos_dimos_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def dimensionalos_dimos_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_dimensionalos_dimos_available",
    "dimensionalos_dimos_get_info",
    "dimensionalos_dimos_memory_add",
    "dimensionalos_dimos_memory_search",
    "dimensionalos_dimos_run",
]
