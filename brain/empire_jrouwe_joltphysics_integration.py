"""Jolt Physics integration for OKTIMAS (1928/550) — physics-engine.

Upstream : https://github.com/jrouwe/joltphysics
License  : MIT
Tier     : native-offline
Ops      : demo | sim_plan | timestep_check | contact_budget

What OKTIMAS does with it: Multithreaded rigid-body physics engine for games.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1928, 'slug': 'jrouwe/joltphysics', 'name': 'Jolt Physics', 'license': 'MIT', 'domain': 'physics-engine', 'summary': 'Multithreaded rigid-body physics engine for games.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_jrouwe_joltphysics_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jrouwe_joltphysics_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jrouwe_joltphysics_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jrouwe_joltphysics_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jrouwe_joltphysics_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jrouwe_joltphysics_available",
    "jrouwe_joltphysics_get_info",
    "jrouwe_joltphysics_memory_add",
    "jrouwe_joltphysics_memory_search",
    "jrouwe_joltphysics_run",
]
