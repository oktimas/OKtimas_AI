"""Werss integration for OKTIMAS (5881/550) — agent-architecture.

Upstream : https://github.com/letuswerss/werss
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: WeRSS - 面向个人自托管场景的微信公众号热度分析系统，AI Powered 订阅内容整理与分析工具，支持订阅管理、摘要 RSS、标签整理、主题归纳、可视化与本地化后台管理, API/MCP调用。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5881, 'slug': 'letuswerss/werss', 'name': 'Werss', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'WeRSS - 面向个人自托管场景的微信公众号热度分析系统，AI Powered 订阅内容整理与分析工具，支持订阅管理、摘要 RSS、标签整理、主题归纳、可视化与本地化后台管理, API/MCP调用。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_letuswerss_werss_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def letuswerss_werss_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def letuswerss_werss_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def letuswerss_werss_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def letuswerss_werss_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_letuswerss_werss_available",
    "letuswerss_werss_get_info",
    "letuswerss_werss_memory_add",
    "letuswerss_werss_memory_search",
    "letuswerss_werss_run",
]
