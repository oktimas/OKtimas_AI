"""Stardust Agent integration for OKTIMAS (6331/550) — rag-graph.

Upstream : https://github.com/cuic19053-hue/stardust-agent
License  : MIT
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: 面向大学生的开源 AI 申报材料工作台，覆盖大创、挑战杯、奖学金等 35 个申报场景。上传学校通知和项目资料，查找原文依据，逐章起草和核对，最后导出可编辑的 Word 文档。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6331, 'slug': 'cuic19053-hue/stardust-agent', 'name': 'Stardust Agent', 'license': 'MIT', 'domain': 'rag-graph', 'summary': '面向大学生的开源 AI 申报材料工作台，覆盖大创、挑战杯、奖学金等 35 个申报场景。上传学校通知和项目资料，查找原文依据，逐章起草和核对，最后导出可编辑的 Word 文档。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_cuic19053_hue_stardust_agent_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def cuic19053_hue_stardust_agent_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def cuic19053_hue_stardust_agent_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def cuic19053_hue_stardust_agent_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def cuic19053_hue_stardust_agent_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_cuic19053_hue_stardust_agent_available",
    "cuic19053_hue_stardust_agent_get_info",
    "cuic19053_hue_stardust_agent_memory_add",
    "cuic19053_hue_stardust_agent_memory_search",
    "cuic19053_hue_stardust_agent_run",
]
