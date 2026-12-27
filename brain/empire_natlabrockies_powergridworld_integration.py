"""PowerGridworld integration for OKTIMAS (6308/550) — rl-environment.

Upstream : https://github.com/NatLabRockies/PowerGridworld
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: PowerGridworld provides users with a lightweight, modular, and customizable framework for creating power-systems-focused, multi-agent Gym environments that readily integrate with existing training frameworks for reinforcement learning…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6308, 'slug': 'NatLabRockies/PowerGridworld', 'name': 'PowerGridworld', 'license': 'BSD-3-Clause', 'domain': 'rl-environment', 'summary': 'PowerGridworld provides users with a lightweight, modular, and customizable framework for creating power-systems-focused, multi-agent Gym environments that readily integrate with existing training frameworks for reinforcement learning…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD 3-Clause "New" or "Revised" License'}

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


def is_natlabrockies_powergridworld_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def natlabrockies_powergridworld_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def natlabrockies_powergridworld_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def natlabrockies_powergridworld_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def natlabrockies_powergridworld_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_natlabrockies_powergridworld_available",
    "natlabrockies_powergridworld_get_info",
    "natlabrockies_powergridworld_memory_add",
    "natlabrockies_powergridworld_memory_search",
    "natlabrockies_powergridworld_run",
]
