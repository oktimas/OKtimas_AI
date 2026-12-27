"""Xiaobai Kanban integration for OKTIMAS (3708/550) — planning.

Upstream : https://github.com/supercli-site/xiaobai-kanban
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | config_review

What OKTIMAS does with it: 中文 AI 编程助手入门教程：认识 Agent、表达需求、安装 CLI 与学习 Git 工作流。 / Chinese beginner guide to coding agents, CLI setup, and Git workflows.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3708, 'slug': 'supercli-site/xiaobai-kanban', 'name': 'Xiaobai Kanban', 'license': 'MIT', 'domain': 'planning', 'summary': '中文 AI 编程助手入门教程：认识 Agent、表达需求、安装 CLI 与学习 Git 工作流。 / Chinese beginner guide to coding agents, CLI setup, and Git workflows.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_supercli_site_xiaobai_kanban_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def supercli_site_xiaobai_kanban_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def supercli_site_xiaobai_kanban_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def supercli_site_xiaobai_kanban_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def supercli_site_xiaobai_kanban_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_supercli_site_xiaobai_kanban_available",
    "supercli_site_xiaobai_kanban_get_info",
    "supercli_site_xiaobai_kanban_memory_add",
    "supercli_site_xiaobai_kanban_memory_search",
    "supercli_site_xiaobai_kanban_run",
]
