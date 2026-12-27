"""Book2startup integration for OKTIMAS (5675/550) — prompt-optimization.

Upstream : https://github.com/ace3000chao/book2startup
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 从经典书籍中蒸馏出AI-Agent可用的技能集（Skills），既能帮助用户快速学习经典理论框架，又能让用户的AI-agnet持续使用经典理论框架，让知识真正转化为适合创业者的认知框架和执行方案。每本书对应一个 <书名>skills 子模块。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5675, 'slug': 'ace3000chao/book2startup', 'name': 'Book2startup', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': '从经典书籍中蒸馏出AI-Agent可用的技能集（Skills），既能帮助用户快速学习经典理论框架，又能让用户的AI-agnet持续使用经典理论框架，让知识真正转化为适合创业者的认知框架和执行方案。每本书对应一个 <书名>skills 子模块。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_ace3000chao_book2startup_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ace3000chao_book2startup_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ace3000chao_book2startup_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ace3000chao_book2startup_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ace3000chao_book2startup_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ace3000chao_book2startup_available",
    "ace3000chao_book2startup_get_info",
    "ace3000chao_book2startup_memory_add",
    "ace3000chao_book2startup_memory_search",
    "ace3000chao_book2startup_run",
]
