"""Ragflow Admin integration for OKTIMAS (9854/550) — rag-graph.

Upstream : https://github.com/tedhappy/ragflow-admin
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: 基于ragflow二次开发的后台管理系统，可以独立运行，支持批量管理知识库、聊天、智能体、用户等，解决ragflow在后台管理上的痛点。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9854, 'slug': 'tedhappy/ragflow-admin', 'name': 'Ragflow Admin', 'license': 'Apache-2.0', 'domain': 'rag-graph', 'summary': '基于ragflow二次开发的后台管理系统，可以独立运行，支持批量管理知识库、聊天、智能体、用户等，解决ragflow在后台管理上的痛点。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_tedhappy_ragflow_admin_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tedhappy_ragflow_admin_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tedhappy_ragflow_admin_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tedhappy_ragflow_admin_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tedhappy_ragflow_admin_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_tedhappy_ragflow_admin_available",
    "tedhappy_ragflow_admin_get_info",
    "tedhappy_ragflow_admin_memory_add",
    "tedhappy_ragflow_admin_memory_search",
    "tedhappy_ragflow_admin_run",
]
