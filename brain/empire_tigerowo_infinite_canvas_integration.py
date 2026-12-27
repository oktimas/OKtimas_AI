"""Infinite Canvas integration for OKTIMAS (295 · tigerowo/infinite-canvas) — image.

Upstream : https://github.com/tigerowo/infinite-canvas
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | image_plan | enhance_plan | augment_plan

What OKTIMAS does with it: 开源 AI 创作工作台，集成无限画布、Agent、导演台、全景图、AI 生图、图片编辑、视频生成、画布编排等，兼容 OpenAI 接口及多种 API 服务 — image plans, enhancement and augmentation budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'tigerowo/infinite-canvas', 'name': 'Infinite Canvas', 'license': 'AGPL-3.0', 'domain': 'image', 'summary': '开源 AI 创作工作台，集成无限画布、Agent、导演台、全景图、AI 生图、图片编辑、视频生成、画布编排等，兼容 OpenAI 接口及多种 API 服务 — image plans, enhancement and augmentation budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0', 'link_status': 'ok', 'user_num': 295, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/tigerowo/infinite-canvas', 'stars': 1964, 'language': 'TypeScript', 'size_kb': 3568, 'default_branch': 'main', 'pushed_at': '2026-12-18T08:42:34Z', 'archived': False, 'w2': True, 'num': 10623}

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


def is_tigerowo_infinite_canvas_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tigerowo_infinite_canvas_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tigerowo_infinite_canvas_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tigerowo_infinite_canvas_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tigerowo_infinite_canvas_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_tigerowo_infinite_canvas_available", "tigerowo_infinite_canvas_get_info",
    "tigerowo_infinite_canvas_memory_add", "tigerowo_infinite_canvas_memory_search", "tigerowo_infinite_canvas_run",
]
