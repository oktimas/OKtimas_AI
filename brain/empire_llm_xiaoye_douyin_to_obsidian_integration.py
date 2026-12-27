"""Douyin To Obsidian integration for OKTIMAS (4974/550) — prompt-optimization.

Upstream : https://github.com/llm-xiaoye/douyin-to-obsidian
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 抖音视频与图文知识入库：本地语音转写与文字识别，按主题生成 Obsidian 笔记，维护索引与日志；由 Agent 驱动，CC Connect 为可选接入。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4974, 'slug': 'llm-xiaoye/douyin-to-obsidian', 'name': 'Douyin To Obsidian', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': '抖音视频与图文知识入库：本地语音转写与文字识别，按主题生成 Obsidian 笔记，维护索引与日志；由 Agent 驱动，CC Connect 为可选接入。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_llm_xiaoye_douyin_to_obsidian_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def llm_xiaoye_douyin_to_obsidian_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def llm_xiaoye_douyin_to_obsidian_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def llm_xiaoye_douyin_to_obsidian_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def llm_xiaoye_douyin_to_obsidian_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_llm_xiaoye_douyin_to_obsidian_available",
    "llm_xiaoye_douyin_to_obsidian_get_info",
    "llm_xiaoye_douyin_to_obsidian_memory_add",
    "llm_xiaoye_douyin_to_obsidian_memory_search",
    "llm_xiaoye_douyin_to_obsidian_run",
]
