"""osrm-backend integration for OKTIMAS (8332/550) — geo-spatial.

Upstream : https://github.com/Project-OSRM/osrm-backend
License  : unverified
Tier     : native-offline
Ops      : demo | tile_index | geojson_check | reproject_plan

What OKTIMAS does with it: osrm-backend (Project-OSRM) — CRS/projection check, tile/layer plan and index budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8332, 'slug': 'Project-OSRM/osrm-backend', 'name': 'osrm-backend', 'license': 'unverified', 'domain': 'geo-spatial', 'summary': 'osrm-backend (Project-OSRM) — CRS/projection check, tile/layer plan and index budget.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_project_osrm_osrm_backend_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def project_osrm_osrm_backend_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def project_osrm_osrm_backend_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def project_osrm_osrm_backend_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def project_osrm_osrm_backend_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_project_osrm_osrm_backend_available",
    "project_osrm_osrm_backend_get_info",
    "project_osrm_osrm_backend_memory_add",
    "project_osrm_osrm_backend_memory_search",
    "project_osrm_osrm_backend_run",
]
