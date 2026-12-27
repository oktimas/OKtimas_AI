"""STAC Spec integration for OKTIMAS (1714/550) — geo-spatial.

Upstream : https://github.com/radiantearth/stac-spec
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | geojson_check | tile_index | reproject_plan

What OKTIMAS does with it: SpatioTemporal Asset Catalog specification for imagery metadata.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1714, 'slug': 'radiantearth/stac-spec', 'name': 'STAC Spec', 'license': 'Apache-2.0', 'domain': 'geo-spatial', 'summary': 'SpatioTemporal Asset Catalog specification for imagery metadata.', 'extra_ops': ['geojson_check', 'tile_index'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_radiantearth_stac_spec_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def radiantearth_stac_spec_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def radiantearth_stac_spec_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def radiantearth_stac_spec_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def radiantearth_stac_spec_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_radiantearth_stac_spec_available",
    "radiantearth_stac_spec_get_info",
    "radiantearth_stac_spec_memory_add",
    "radiantearth_stac_spec_memory_search",
    "radiantearth_stac_spec_run",
]
