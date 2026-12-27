"""Martin integration for OKTIMAS (1984/550) — map-viz.

Upstream : https://github.com/maplibre/martin
License  : unverified
Tier     : native-offline
Ops      : demo | map_layer_plan | map_source_check | map_budget

What OKTIMAS does with it: PostGIS/PMTiles vector-tile server.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1984, 'slug': 'maplibre/martin', 'name': 'Martin', 'license': 'unverified', 'domain': 'map-viz', 'summary': 'PostGIS/PMTiles vector-tile server.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_maplibre_martin_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def maplibre_martin_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def maplibre_martin_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def maplibre_martin_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def maplibre_martin_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_maplibre_martin_available",
    "maplibre_martin_get_info",
    "maplibre_martin_memory_add",
    "maplibre_martin_memory_search",
    "maplibre_martin_run",
]
