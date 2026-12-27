"""Swarm Forge integration for OKTIMAS (2903/550) — multi-agent.

Upstream : https://github.com/unclebob/swarm-forge
License  : unverified
Tier     : native-offline
Ops      : demo | action_plan | role_plan | debate_round | consensus_check | turn_budget

What OKTIMAS does with it: Simple tool for coordinating several AI agents.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2903, 'slug': 'unclebob/swarm-forge', 'name': 'Swarm Forge', 'license': 'unverified', 'domain': 'multi-agent', 'summary': 'Simple tool for coordinating several AI agents.', 'extra_ops': ['action_plan'], 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_unclebob_swarm_forge_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def unclebob_swarm_forge_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def unclebob_swarm_forge_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def unclebob_swarm_forge_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def unclebob_swarm_forge_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_unclebob_swarm_forge_available",
    "unclebob_swarm_forge_get_info",
    "unclebob_swarm_forge_memory_add",
    "unclebob_swarm_forge_memory_search",
    "unclebob_swarm_forge_run",
]
