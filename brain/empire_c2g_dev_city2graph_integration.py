"""City2graph integration for OKTIMAS (184 · c2g-dev/city2graph) — geo-spatial.

Upstream : https://github.com/c2g-dev/city2graph
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | tile_index | geojson_check | reproject_plan

What OKTIMAS does with it: Transform geospatial relations into graphs for Graph Neural Networks and spatial network analysis — tile indexes, GeoJSON checks and reprojection plans.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'c2g-dev/city2graph', 'name': 'City2graph', 'license': 'BSD-3-Clause', 'domain': 'geo-spatial', 'summary': 'Transform geospatial relations into graphs for Graph Neural Networks and spatial network analysis — tile indexes, GeoJSON checks and reprojection plans.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'BSD 3-Clause "New" or "Revised" License', 'link_status': 'ok', 'user_num': 184, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/c2g-dev/city2graph', 'stars': 2090, 'language': 'Python', 'size_kb': 385971, 'default_branch': 'main', 'pushed_at': '2026-12-19T11:17:30Z', 'archived': False, 'w2': True, 'num': 10517}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_c2g_dev_city2graph_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def c2g_dev_city2graph_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def c2g_dev_city2graph_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def c2g_dev_city2graph_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def c2g_dev_city2graph_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_c2g_dev_city2graph_available", "c2g_dev_city2graph_get_info",
    "c2g_dev_city2graph_memory_add", "c2g_dev_city2graph_memory_search", "c2g_dev_city2graph_run",
]
