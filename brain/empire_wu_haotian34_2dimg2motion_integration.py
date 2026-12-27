"""2dimg2motion integration for OKTIMAS (10484/550) — rl-environment.

Upstream : https://github.com/WU-HAOTIAN34/2dimg2motion
License  : MIT
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: Agent skill for converting 2D character into style-consistent transparent animation sequences and spritesheets for game engines | 用于将静态 2D 角色/物体图片，通过 agent 转化为一致的透明背景游戏动画序列帧。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10484, 'slug': 'WU-HAOTIAN34/2dimg2motion', 'name': '2dimg2motion', 'license': 'MIT', 'domain': 'rl-environment', 'summary': 'Agent skill for converting 2D character into style-consistent transparent animation sequences and spritesheets for game engines | 用于将静态 2D 角色/物体图片，通过 agent 转化为一致的透明背景游戏动画序列帧。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_wu_haotian34_2dimg2motion_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def wu_haotian34_2dimg2motion_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def wu_haotian34_2dimg2motion_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def wu_haotian34_2dimg2motion_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def wu_haotian34_2dimg2motion_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_wu_haotian34_2dimg2motion_available",
    "wu_haotian34_2dimg2motion_get_info",
    "wu_haotian34_2dimg2motion_memory_add",
    "wu_haotian34_2dimg2motion_memory_search",
    "wu_haotian34_2dimg2motion_run",
]
