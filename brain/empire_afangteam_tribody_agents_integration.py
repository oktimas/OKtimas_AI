"""TriBody Agents integration for OKTIMAS (9866/550) — interpretability.

Upstream : https://github.com/AFangTeam/TriBody-Agents
License  : MIT
Tier     : native-offline
Ops      : demo | score | compare | compress

What OKTIMAS does with it: Multi-agent cockpit and 3D orbit with automatic Antigravity quota and activity tracking. 三体多 Agent 监工台，自动同步反重力额度与忙闲。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9866, 'slug': 'AFangTeam/TriBody-Agents', 'name': 'TriBody Agents', 'license': 'MIT', 'domain': 'interpretability', 'summary': 'Multi-agent cockpit and 3D orbit with automatic Antigravity quota and activity tracking. 三体多 Agent 监工台，自动同步反重力额度与忙闲。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_afangteam_tribody_agents_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def afangteam_tribody_agents_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def afangteam_tribody_agents_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def afangteam_tribody_agents_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def afangteam_tribody_agents_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_afangteam_tribody_agents_available",
    "afangteam_tribody_agents_get_info",
    "afangteam_tribody_agents_memory_add",
    "afangteam_tribody_agents_memory_search",
    "afangteam_tribody_agents_run",
]
