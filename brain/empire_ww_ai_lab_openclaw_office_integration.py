"""Openclaw Office integration for OKTIMAS (3994/550) — prompt-optimization.

Upstream : https://github.com/WW-AI-Lab/openclaw-office
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: OpenClaw Multi-Agent 系统的可视化监控与 Skills 开发平台。将 AI 聊天机器人进化为可编程的 Skills 系统——创建、开发、调试和部署可复用的技能，搭配实时虚拟办公室仪表盘监控 Agent 协作。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3994, 'slug': 'WW-AI-Lab/openclaw-office', 'name': 'Openclaw Office', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'OpenClaw Multi-Agent 系统的可视化监控与 Skills 开发平台。将 AI 聊天机器人进化为可编程的 Skills 系统——创建、开发、调试和部署可复用的技能，搭配实时虚拟办公室仪表盘监控 Agent 协作。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_ww_ai_lab_openclaw_office_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ww_ai_lab_openclaw_office_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ww_ai_lab_openclaw_office_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ww_ai_lab_openclaw_office_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ww_ai_lab_openclaw_office_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ww_ai_lab_openclaw_office_available",
    "ww_ai_lab_openclaw_office_get_info",
    "ww_ai_lab_openclaw_office_memory_add",
    "ww_ai_lab_openclaw_office_memory_search",
    "ww_ai_lab_openclaw_office_run",
]
