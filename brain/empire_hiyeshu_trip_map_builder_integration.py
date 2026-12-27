"""Trip Map Builder integration for OKTIMAS (9944/550) — prompt-optimization.

Upstream : https://github.com/hiyeshu/trip-map-builder
License  : unverified
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 旅行行程规划技能：规划 → 小红书调研 → 交互式地图页面 | Agent Skill for trip planning with 小红书 research and interactive map generation.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9944, 'slug': 'hiyeshu/trip-map-builder', 'name': 'Trip Map Builder', 'license': 'unverified', 'domain': 'prompt-optimization', 'summary': '旅行行程规划技能：规划 → 小红书调研 → 交互式地图页面 | Agent Skill for trip planning with 小红书 research and interactive map generation.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_hiyeshu_trip_map_builder_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def hiyeshu_trip_map_builder_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def hiyeshu_trip_map_builder_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def hiyeshu_trip_map_builder_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def hiyeshu_trip_map_builder_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_hiyeshu_trip_map_builder_available",
    "hiyeshu_trip_map_builder_get_info",
    "hiyeshu_trip_map_builder_memory_add",
    "hiyeshu_trip_map_builder_memory_search",
    "hiyeshu_trip_map_builder_run",
]
