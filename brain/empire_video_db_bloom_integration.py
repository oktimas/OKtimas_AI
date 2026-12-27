"""Bloom integration for OKTIMAS (5592/550) — agent-architecture.

Upstream : https://github.com/video-db/bloom
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: An open source, agentic Loom alternative. Record locally, make recordings AI-ready, and run workflows on top.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5592, 'slug': 'video-db/bloom', 'name': 'Bloom', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'An open source, agentic Loom alternative. Record locally, make recordings AI-ready, and run workflows on top.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_video_db_bloom_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def video_db_bloom_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def video_db_bloom_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def video_db_bloom_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def video_db_bloom_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_video_db_bloom_available",
    "video_db_bloom_get_info",
    "video_db_bloom_memory_add",
    "video_db_bloom_memory_search",
    "video_db_bloom_run",
]
