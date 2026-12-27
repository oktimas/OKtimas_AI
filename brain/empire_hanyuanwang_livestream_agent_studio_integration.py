"""LiveStream Agent Studio integration for OKTIMAS (240 · HanyuanWang/LiveStream-Agent-Studio) — e-commerce.

Upstream : https://github.com/HanyuanWang/LiveStream-Agent-Studio
License  : MIT
Tier     : native-offline
Ops      : demo | store_plan | store_catalog_check | store_budget

What OKTIMAS does with it: 面向抖音直播电商的 Windows 本地 AI Agent Studio，贯通主播发现、直播洞察、直播复盘与短视频内容编导的统一智能工作流。 — storefront plans, catalog checks and order budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'HanyuanWang/LiveStream-Agent-Studio', 'name': 'LiveStream Agent Studio', 'license': 'MIT', 'domain': 'e-commerce', 'summary': '面向抖音直播电商的 Windows 本地 AI Agent Studio，贯通主播发现、直播洞察、直播复盘与短视频内容编导的统一智能工作流。 — storefront plans, catalog checks and order budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 240, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/HanyuanWang/LiveStream-Agent-Studio', 'stars': 1960, 'language': 'Python', 'size_kb': 835, 'default_branch': 'main', 'pushed_at': '2026-08-24T02:48:43Z', 'archived': False, 'w2': True, 'num': 10571}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_hanyuanwang_livestream_agent_studio_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def hanyuanwang_livestream_agent_studio_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def hanyuanwang_livestream_agent_studio_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def hanyuanwang_livestream_agent_studio_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def hanyuanwang_livestream_agent_studio_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_hanyuanwang_livestream_agent_studio_available", "hanyuanwang_livestream_agent_studio_get_info",
    "hanyuanwang_livestream_agent_studio_memory_add", "hanyuanwang_livestream_agent_studio_memory_search", "hanyuanwang_livestream_agent_studio_run",
]
