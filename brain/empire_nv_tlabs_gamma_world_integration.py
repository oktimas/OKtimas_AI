"""Gamma World integration for OKTIMAS (12060/550) — rl-environment.

Upstream : https://github.com/nv-tlabs/Gamma-World
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: Implementation of Gamma-World: Generative Multi-Agent World Modeling Beyond Two Players.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 12060, 'slug': 'nv-tlabs/Gamma-World', 'name': 'Gamma World', 'license': 'Apache-2.0', 'domain': 'rl-environment', 'summary': 'Implementation of Gamma-World: Generative Multi-Agent World Modeling Beyond Two Players.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_nv_tlabs_gamma_world_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def nv_tlabs_gamma_world_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def nv_tlabs_gamma_world_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def nv_tlabs_gamma_world_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def nv_tlabs_gamma_world_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_nv_tlabs_gamma_world_available",
    "nv_tlabs_gamma_world_get_info",
    "nv_tlabs_gamma_world_memory_add",
    "nv_tlabs_gamma_world_memory_search",
    "nv_tlabs_gamma_world_run",
]
