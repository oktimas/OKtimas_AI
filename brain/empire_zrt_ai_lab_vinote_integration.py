"""ViNote integration for OKTIMAS (12448/550) — rag-graph.

Upstream : https://github.com/zrt-ai-lab/ViNote
License  : MIT
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: ViNote 2.0 · Video to Everything｜开源、本地优先的视频知识库：B 站 / YouTube / 抖音视频转带时间轴原文，边转录边出 AI 总结，自动生成知识卡片与思维导图；BM25 + 向量混合检索跨视频问答，一句话精准定位到原片片段；DeepSeek Harness Agent 一句话全网找片。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 12448, 'slug': 'zrt-ai-lab/ViNote', 'name': 'ViNote', 'license': 'MIT', 'domain': 'rag-graph', 'summary': 'ViNote 2.0 · Video to Everything｜开源、本地优先的视频知识库：B 站 / YouTube / 抖音视频转带时间轴原文，边转录边出 AI 总结，自动生成知识卡片与思维导图；BM25 + 向量混合检索跨视频问答，一句话精准定位到原片片段；DeepSeek Harness Agent 一句话全网找片。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_zrt_ai_lab_vinote_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def zrt_ai_lab_vinote_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def zrt_ai_lab_vinote_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def zrt_ai_lab_vinote_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def zrt_ai_lab_vinote_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_zrt_ai_lab_vinote_available",
    "zrt_ai_lab_vinote_get_info",
    "zrt_ai_lab_vinote_memory_add",
    "zrt_ai_lab_vinote_memory_search",
    "zrt_ai_lab_vinote_run",
]
