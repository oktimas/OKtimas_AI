"""Langchain In Action integration for OKTIMAS (3966/550) — agent-architecture.

Upstream : https://github.com/huangjia2019/langchain-in-action
License  : unverified
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Practical LangChain patterns and implementations for real-world LLM applications. 极客时间：LangChain实战课 - 这是LangChain框架早期设计的一系列重点模块的直接而清晰的示例和讲解。随着LangChain的快速演进，有些代码需要安装新的版本进行迭代。希望大家在快速浏览课程概念（仍有价值）的同时，自行学习LangChain最新的代码和进展。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3966, 'slug': 'huangjia2019/langchain-in-action', 'name': 'Langchain In Action', 'license': 'unverified', 'domain': 'agent-architecture', 'summary': 'Practical LangChain patterns and implementations for real-world LLM applications. 极客时间：LangChain实战课 - 这是LangChain框架早期设计的一系列重点模块的直接而清晰的示例和讲解。随着LangChain的快速演进，有些代码需要安装新的版本进行迭代。希望大家在快速浏览课程概念（仍有价值）的同时，自行学习LangChain最新的代码和进展。.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_huangjia2019_langchain_in_action_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def huangjia2019_langchain_in_action_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def huangjia2019_langchain_in_action_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def huangjia2019_langchain_in_action_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def huangjia2019_langchain_in_action_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_huangjia2019_langchain_in_action_available",
    "huangjia2019_langchain_in_action_get_info",
    "huangjia2019_langchain_in_action_memory_add",
    "huangjia2019_langchain_in_action_memory_search",
    "huangjia2019_langchain_in_action_run",
]
