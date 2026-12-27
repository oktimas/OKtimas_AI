"""geopandas integration for OKTIMAS (3221/550) — geo-spatial.

Upstream : https://github.com/geopandas/geopandas
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | tile_index | geojson_check | reproject_plan

What OKTIMAS does with it: GeoPandas: pandas dataframes with geometry operations

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3221, 'slug': 'geopandas/geopandas', 'name': 'geopandas', 'license': 'BSD-3-Clause', 'domain': 'geo-spatial', 'summary': 'GeoPandas: pandas dataframes with geometry operations', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE.txt)'}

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


def is_geopandas_geopandas_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def geopandas_geopandas_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def geopandas_geopandas_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def geopandas_geopandas_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def geopandas_geopandas_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_geopandas_geopandas_available",
    "geopandas_geopandas_get_info",
    "geopandas_geopandas_memory_add",
    "geopandas_geopandas_memory_search",
    "geopandas_geopandas_run",
]
