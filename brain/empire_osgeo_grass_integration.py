"""GRASS GIS integration for OKTIMAS (1713/550) — geo-spatial.

Upstream : https://github.com/OSGeo/grass
License  : GPL-2.0
Tier     : native-offline
Ops      : demo | geojson_check | reproject_plan | tile_index

What OKTIMAS does with it: Full geospatial processing suite with raster and vector tools.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1713, 'slug': 'OSGeo/grass', 'name': 'GRASS GIS', 'license': 'GPL-2.0', 'domain': 'geo-spatial', 'summary': 'Full geospatial processing suite with raster and vector tools.', 'extra_ops': ['geojson_check', 'reproject_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-2.0 (read from COPYING)'}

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


def is_osgeo_grass_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def osgeo_grass_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def osgeo_grass_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def osgeo_grass_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def osgeo_grass_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_osgeo_grass_available",
    "osgeo_grass_get_info",
    "osgeo_grass_memory_add",
    "osgeo_grass_memory_search",
    "osgeo_grass_run",
]
