"""Ncm Listening Profile integration for OKTIMAS (4829/550) — rag-graph.

Upstream : https://github.com/dragonknightk/ncm-listening-profile
License  : MIT-0
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: 把你的网易云歌单与听歌排行变成一份深度自我画像 —— 支持 Windows / macOS 的本地数据采集与 AI 画像分析 Skill.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4829, 'slug': 'dragonknightk/ncm-listening-profile', 'name': 'Ncm Listening Profile', 'license': 'MIT-0', 'domain': 'rag-graph', 'summary': '把你的网易云歌单与听歌排行变成一份深度自我画像 —— 支持 Windows / macOS 的本地数据采集与 AI 画像分析 Skill.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT No Attribution'}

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


def is_dragonknightk_ncm_listening_profile_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def dragonknightk_ncm_listening_profile_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def dragonknightk_ncm_listening_profile_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def dragonknightk_ncm_listening_profile_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def dragonknightk_ncm_listening_profile_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_dragonknightk_ncm_listening_profile_available",
    "dragonknightk_ncm_listening_profile_get_info",
    "dragonknightk_ncm_listening_profile_memory_add",
    "dragonknightk_ncm_listening_profile_memory_search",
    "dragonknightk_ncm_listening_profile_run",
]
