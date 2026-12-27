"""Deep Search Pro integration for OKTIMAS (5940/550) — agent-architecture.

Upstream : https://github.com/waseens/deep-search-pro
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Deep Search Pro —— 一个不到 1000 行的多智能体协作搜索系统。基于 LangChain + FastAPI + WebSocket，主智能体调度 3 个子智能体（网络搜索、数据库查询、知识库检索）协同完成复杂任务。AI Agent 入门学习的最佳实战项目。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5940, 'slug': 'waseens/deep-search-pro', 'name': 'Deep Search Pro', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'Deep Search Pro —— 一个不到 1000 行的多智能体协作搜索系统。基于 LangChain + FastAPI + WebSocket，主智能体调度 3 个子智能体（网络搜索、数据库查询、知识库检索）协同完成复杂任务。AI Agent 入门学习的最佳实战项目。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_waseens_deep_search_pro_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def waseens_deep_search_pro_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def waseens_deep_search_pro_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def waseens_deep_search_pro_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def waseens_deep_search_pro_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_waseens_deep_search_pro_available",
    "waseens_deep_search_pro_get_info",
    "waseens_deep_search_pro_memory_add",
    "waseens_deep_search_pro_memory_search",
    "waseens_deep_search_pro_run",
]
