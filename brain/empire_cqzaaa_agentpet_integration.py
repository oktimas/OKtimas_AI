"""AgentPet integration for OKTIMAS (5807/550) — agent-architecture.

Upstream : https://github.com/cqzaaa/AgentPet
License  : unverified
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: AgentPet 是一款基于 Electron + React打造的桌面智能 AI 助手。它拥有生动的 Live2D 动态外观与自主决策 Agent 引擎，同时支持 SSH 远程连接与Computer User，内置工具箱与 MCP 协议，AgentPet 可以完成网页搜索、代码开发、终端操作和 Office 文档处理，并基于 ACP 协议支持多 Agent 本地、远程调度.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5807, 'slug': 'cqzaaa/AgentPet', 'name': 'AgentPet', 'license': 'unverified', 'domain': 'agent-architecture', 'summary': 'AgentPet 是一款基于 Electron + React打造的桌面智能 AI 助手。它拥有生动的 Live2D 动态外观与自主决策 Agent 引擎，同时支持 SSH 远程连接与Computer User，内置工具箱与 MCP 协议，AgentPet 可以完成网页搜索、代码开发、终端操作和 Office 文档处理，并基于 ACP 协议支持多 Agent 本地、远程调度.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_cqzaaa_agentpet_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def cqzaaa_agentpet_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def cqzaaa_agentpet_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def cqzaaa_agentpet_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def cqzaaa_agentpet_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_cqzaaa_agentpet_available",
    "cqzaaa_agentpet_get_info",
    "cqzaaa_agentpet_memory_add",
    "cqzaaa_agentpet_memory_search",
    "cqzaaa_agentpet_run",
]
