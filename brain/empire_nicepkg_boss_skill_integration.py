"""Boss Skill integration for OKTIMAS (6211/550) — prompt-optimization.

Upstream : https://github.com/nicepkg/boss-skill
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 把老板蒸馏成 AI Skill — PUA检测(10大厂流派) · 反击教练(三档话术) · 画饼鉴定 · 证据收集 · 劳动法速查 · 翻车模拟(互动文字游戏) · 汇报优化 · 老板心理预测。整活的外壳，认真保护打工人的内核。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6211, 'slug': 'nicepkg/boss-skill', 'name': 'Boss Skill', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': '把老板蒸馏成 AI Skill — PUA检测(10大厂流派) · 反击教练(三档话术) · 画饼鉴定 · 证据收集 · 劳动法速查 · 翻车模拟(互动文字游戏) · 汇报优化 · 老板心理预测。整活的外壳，认真保护打工人的内核。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_nicepkg_boss_skill_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def nicepkg_boss_skill_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def nicepkg_boss_skill_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def nicepkg_boss_skill_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def nicepkg_boss_skill_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_nicepkg_boss_skill_available",
    "nicepkg_boss_skill_get_info",
    "nicepkg_boss_skill_memory_add",
    "nicepkg_boss_skill_memory_search",
    "nicepkg_boss_skill_run",
]
