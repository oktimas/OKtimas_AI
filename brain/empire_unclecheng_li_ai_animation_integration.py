"""AI Animation integration for OKTIMAS (269 · Unclecheng-li/AI_Animation) — prompt-optimization.

Upstream : https://github.com/Unclecheng-li/AI_Animation
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 本项目整理了用于生成[炫酷 HTML 动画网页]的 AI Prompts，涵盖动画效果、3D 可视化、PPT 风格演示、UI 美化等多个类别。 — prompt scoring, search-space and evolution plans.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'Unclecheng-li/AI_Animation', 'name': 'AI Animation', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': '本项目整理了用于生成[炫酷 HTML 动画网页]的 AI Prompts，涵盖动画效果、3D 可视化、PPT 风格演示、UI 美化等多个类别。 — prompt scoring, search-space and evolution plans.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 269, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/Unclecheng-li/AI_Animation', 'stars': 1979, 'language': 'HTML', 'size_kb': 569480, 'default_branch': 'master', 'pushed_at': '2026-12-20T13:13:53Z', 'archived': False, 'w2': True, 'num': 10599}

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


def is_unclecheng_li_ai_animation_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def unclecheng_li_ai_animation_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def unclecheng_li_ai_animation_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def unclecheng_li_ai_animation_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def unclecheng_li_ai_animation_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_unclecheng_li_ai_animation_available", "unclecheng_li_ai_animation_get_info",
    "unclecheng_li_ai_animation_memory_add", "unclecheng_li_ai_animation_memory_search", "unclecheng_li_ai_animation_run",
]
