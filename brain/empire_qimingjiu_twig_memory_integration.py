"""Twig Memory integration for OKTIMAS (4665/550) — memory.

Upstream : https://github.com/qimingjiu/twig-memory
License  : MIT
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: 衔枝 Twig · 叙事记忆引擎 — 面向长程 agent 的开源记忆基础设施：三层叙事记忆 + 情感层（日记/心迹/便签/印章）+ 记忆书前端.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4665, 'slug': 'qimingjiu/twig-memory', 'name': 'Twig Memory', 'license': 'MIT', 'domain': 'memory', 'summary': '衔枝 Twig · 叙事记忆引擎 — 面向长程 agent 的开源记忆基础设施：三层叙事记忆 + 情感层（日记/心迹/便签/印章）+ 记忆书前端.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_qimingjiu_twig_memory_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def qimingjiu_twig_memory_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def qimingjiu_twig_memory_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def qimingjiu_twig_memory_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def qimingjiu_twig_memory_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_qimingjiu_twig_memory_available",
    "qimingjiu_twig_memory_get_info",
    "qimingjiu_twig_memory_memory_add",
    "qimingjiu_twig_memory_memory_search",
    "qimingjiu_twig_memory_run",
]
