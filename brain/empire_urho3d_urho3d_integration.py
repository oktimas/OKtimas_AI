"""Urho3D integration for OKTIMAS (3618/550) — game-engine.

Upstream : https://github.com/urho3d/Urho3D
License  : unverified
Tier     : native-offline
Ops      : demo | engine_plan | engine_profile | asset_pipeline

What OKTIMAS does with it: Urho3D (urho3d) — engine selection, capability profile and asset-pipeline planning for games and simulations.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3618, 'slug': 'urho3d/Urho3D', 'name': 'Urho3D', 'license': 'unverified', 'domain': 'game-engine', 'summary': 'Urho3D (urho3d) — engine selection, capability profile and asset-pipeline planning for games and simulations.', 'link_status': 'archived', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_urho3d_urho3d_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def urho3d_urho3d_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def urho3d_urho3d_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def urho3d_urho3d_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def urho3d_urho3d_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_urho3d_urho3d_available",
    "urho3d_urho3d_get_info",
    "urho3d_urho3d_memory_add",
    "urho3d_urho3d_memory_search",
    "urho3d_urho3d_run",
]
