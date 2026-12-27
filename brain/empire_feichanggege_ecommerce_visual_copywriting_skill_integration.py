"""Ecommerce Visual Copywriting Skill integration for OKTIMAS (429 · feichanggege/ecommerce-visual-copywriting-skill) — agent-skills.

Upstream : https://github.com/feichanggege/ecommerce-visual-copywriting-skill
License  : MIT
Tier     : native-offline
Ops      : demo | skill_plan | skill_manifest_check | skill_token_budget | skill_matrix

What OKTIMAS does with it: 电商视觉文案设计SOP Skill - 让电商设计小白也能一键做出5年资深设计经验的商品图片.兼容 Claude / Codex / Cursor / Workbuddy 等 SKILL.md Agent. AI-powered e-commerce visual strategy skill for main images, PDP/A+, copywriting,… — agent-skill manifest checks, trigger planning and context budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'feichanggege/ecommerce-visual-copywriting-skill', 'name': 'Ecommerce Visual Copywriting Skill', 'license': 'MIT', 'domain': 'agent-skills', 'summary': '电商视觉文案设计SOP Skill - 让电商设计小白也能一键做出5年资深设计经验的商品图片.兼容 Claude / Codex / Cursor / Workbuddy 等 SKILL.md Agent. AI-powered e-commerce visual strategy skill for main images, PDP/A+, copywriting,… — agent-skill manifest checks, trigger planning and context budget.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 429, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/feichanggege/ecommerce-visual-copywriting-skill', 'stars': 1819, 'language': 'Python', 'size_kb': 19138, 'default_branch': 'main', 'pushed_at': '2026-12-16T04:26:38Z', 'archived': False, 'w2': True, 'num': 10750}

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


def is_feichanggege_ecommerce_visual_copywriting_skill_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def feichanggege_ecommerce_visual_copywriting_skill_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def feichanggege_ecommerce_visual_copywriting_skill_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def feichanggege_ecommerce_visual_copywriting_skill_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def feichanggege_ecommerce_visual_copywriting_skill_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_feichanggege_ecommerce_visual_copywriting_skill_available", "feichanggege_ecommerce_visual_copywriting_skill_get_info",
    "feichanggege_ecommerce_visual_copywriting_skill_memory_add", "feichanggege_ecommerce_visual_copywriting_skill_memory_search", "feichanggege_ecommerce_visual_copywriting_skill_run",
]
