"""WebODM integration for OKTIMAS (3192/550) — 3d-reconstruction.

Upstream : https://github.com/WebODM/WebODM
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | scene_plan | splat_budget | camera_plan

What OKTIMAS does with it: Web front end and job manager for OpenDroneMap processing

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3192, 'slug': 'WebODM/WebODM', 'name': 'WebODM', 'license': 'AGPL-3.0', 'domain': '3d-reconstruction', 'summary': 'Web front end and job manager for OpenDroneMap processing', 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE.md)'}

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


def is_webodm_webodm_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def webodm_webodm_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def webodm_webodm_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def webodm_webodm_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def webodm_webodm_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_webodm_webodm_available",
    "webodm_webodm_get_info",
    "webodm_webodm_memory_add",
    "webodm_webodm_memory_search",
    "webodm_webodm_run",
]
