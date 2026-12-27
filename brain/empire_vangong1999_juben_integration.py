"""Juben integration for OKTIMAS (6747/550) — memory.

Upstream : https://github.com/VanGong1999/juben
License  : MIT
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: multi-agent platform for short-drama planning, writing & evaluation — 40+ specialized AI agents|AI影视多智能体创作平台：40+ 专业 AI Agent，覆盖策划、创作、评估全流程；多智能体协作编排批量生成剧本提示词｜人物小传｜故事大纲｜飞书集成｜AI影视自动化工作流｜竖屏短剧长剧IP改编｜情节题材提炼｜拉片人物剧集故事五元素分析｜知识图谱|SKills,Tools,Memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6747, 'slug': 'VanGong1999/juben', 'name': 'Juben', 'license': 'MIT', 'domain': 'memory', 'summary': 'multi-agent platform for short-drama planning, writing & evaluation — 40+ specialized AI agents|AI影视多智能体创作平台：40+ 专业 AI Agent，覆盖策划、创作、评估全流程；多智能体协作编排批量生成剧本提示词｜人物小传｜故事大纲｜飞书集成｜AI影视自动化工作流｜竖屏短剧长剧IP改编｜情节题材提炼｜拉片人物剧集故事五元素分析｜知识图谱|SKills,Tools,Memory.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_vangong1999_juben_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def vangong1999_juben_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def vangong1999_juben_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def vangong1999_juben_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def vangong1999_juben_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_vangong1999_juben_available",
    "vangong1999_juben_get_info",
    "vangong1999_juben_memory_add",
    "vangong1999_juben_memory_search",
    "vangong1999_juben_run",
]
