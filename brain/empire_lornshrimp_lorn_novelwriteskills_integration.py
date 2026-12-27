"""Lorn NovelWriteSkills integration for OKTIMAS (9973/550) — prompt-optimization.

Upstream : https://github.com/lornshrimp/Lorn.NovelWriteSkills
License  : unverified
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 一个面向长篇网文 / 小说创作工作流的 AI 写作资产库。它不是“随手堆提示词”的仓库，而是一套围绕 题材设计 → 大纲搭建 → 章节创作 → 审阅润色 → 多平台改写 → 质量门禁 → 分发落盘 搭起来的可复用写作系统。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9973, 'slug': 'lornshrimp/Lorn.NovelWriteSkills', 'name': 'Lorn NovelWriteSkills', 'license': 'unverified', 'domain': 'prompt-optimization', 'summary': '一个面向长篇网文 / 小说创作工作流的 AI 写作资产库。它不是“随手堆提示词”的仓库，而是一套围绕 题材设计 → 大纲搭建 → 章节创作 → 审阅润色 → 多平台改写 → 质量门禁 → 分发落盘 搭起来的可复用写作系统。.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_lornshrimp_lorn_novelwriteskills_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def lornshrimp_lorn_novelwriteskills_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def lornshrimp_lorn_novelwriteskills_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def lornshrimp_lorn_novelwriteskills_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def lornshrimp_lorn_novelwriteskills_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_lornshrimp_lorn_novelwriteskills_available",
    "lornshrimp_lorn_novelwriteskills_get_info",
    "lornshrimp_lorn_novelwriteskills_memory_add",
    "lornshrimp_lorn_novelwriteskills_memory_search",
    "lornshrimp_lorn_novelwriteskills_run",
]
