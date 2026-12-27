"""Bilibili Douyin Notes integration for OKTIMAS (5938/550) — prompt-optimization.

Upstream : https://github.com/lucky-Luor/bilibili-douyin-notes
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 把 B站 / 抖音 / YouTube / 小红书视频一键整理成 Markdown 课堂笔记的 AI Agent Skill：字幕抓取 + 本地语音识别 + 笔记模板，免登录、不调付费 API.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5938, 'slug': 'lucky-Luor/bilibili-douyin-notes', 'name': 'Bilibili Douyin Notes', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': '把 B站 / 抖音 / YouTube / 小红书视频一键整理成 Markdown 课堂笔记的 AI Agent Skill：字幕抓取 + 本地语音识别 + 笔记模板，免登录、不调付费 API.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_lucky_luor_bilibili_douyin_notes_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def lucky_luor_bilibili_douyin_notes_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def lucky_luor_bilibili_douyin_notes_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def lucky_luor_bilibili_douyin_notes_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def lucky_luor_bilibili_douyin_notes_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_lucky_luor_bilibili_douyin_notes_available",
    "lucky_luor_bilibili_douyin_notes_get_info",
    "lucky_luor_bilibili_douyin_notes_memory_add",
    "lucky_luor_bilibili_douyin_notes_memory_search",
    "lucky_luor_bilibili_douyin_notes_run",
]
