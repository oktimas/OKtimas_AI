"""Langchain1 0 Langgraph1 0 Learning integration for OKTIMAS (3718/550) — agent-architecture.

Upstream : https://github.com/BrandPeng/Langchain1.0-Langgraph1.0-Learning
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 这是一个 LangChain 1.0 和 LangGraph 1.0 的学习仓库，学习如何进行agent开发，涵盖从基础概念到实战项目的完整学习路径。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3718, 'slug': 'BrandPeng/Langchain1.0-Langgraph1.0-Learning', 'name': 'Langchain1 0 Langgraph1 0 Learning', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': '这是一个 LangChain 1.0 和 LangGraph 1.0 的学习仓库，学习如何进行agent开发，涵盖从基础概念到实战项目的完整学习路径。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_brandpeng_langchain1_0_langgraph1_0_learning_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def brandpeng_langchain1_0_langgraph1_0_learning_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def brandpeng_langchain1_0_langgraph1_0_learning_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def brandpeng_langchain1_0_langgraph1_0_learning_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def brandpeng_langchain1_0_langgraph1_0_learning_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_brandpeng_langchain1_0_langgraph1_0_learning_available",
    "brandpeng_langchain1_0_langgraph1_0_learning_get_info",
    "brandpeng_langchain1_0_langgraph1_0_learning_memory_add",
    "brandpeng_langchain1_0_langgraph1_0_learning_memory_search",
    "brandpeng_langchain1_0_langgraph1_0_learning_run",
]
