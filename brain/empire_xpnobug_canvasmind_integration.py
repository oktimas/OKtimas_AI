"""CanvasMind integration for OKTIMAS (5559/550) — prompt-optimization.

Upstream : https://github.com/xpnobug/CanvasMind
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: CanvasMind 是一款基于 Vue 3 构建的一站式 AI 创作与后台运营平台。它以无限画布为核心交互界面，无缝整合图片生成、视频编辑等创作工具，并内置自研 Agent Loop 代理内核，支持通过在画布内使用自然语言调度 Skill 技能，实现从构思到执行的闭环协作。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5559, 'slug': 'xpnobug/CanvasMind', 'name': 'CanvasMind', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'CanvasMind 是一款基于 Vue 3 构建的一站式 AI 创作与后台运营平台。它以无限画布为核心交互界面，无缝整合图片生成、视频编辑等创作工具，并内置自研 Agent Loop 代理内核，支持通过在画布内使用自然语言调度 Skill 技能，实现从构思到执行的闭环协作。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_xpnobug_canvasmind_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def xpnobug_canvasmind_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def xpnobug_canvasmind_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def xpnobug_canvasmind_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def xpnobug_canvasmind_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_xpnobug_canvasmind_available",
    "xpnobug_canvasmind_get_info",
    "xpnobug_canvasmind_memory_add",
    "xpnobug_canvasmind_memory_search",
    "xpnobug_canvasmind_run",
]
