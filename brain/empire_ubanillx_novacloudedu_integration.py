"""NovaCloudEdu integration for OKTIMAS (6405/550) — agent-architecture.

Upstream : https://github.com/Ubanillx/NovaCloudEdu
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 智云星课是一款面向教育领域的AI+ SaaS 平台，支持多端访问（Web + 移动端），集成了课程管理、班级管理、电子书阅读、学习进度跟踪等核心教育功能，并通过 AI 智能助手、知识库、工作流、MCP和推荐系统提升学习体验。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6405, 'slug': 'Ubanillx/NovaCloudEdu', 'name': 'NovaCloudEdu', 'license': 'NOASSERTION', 'domain': 'agent-architecture', 'summary': '智云星课是一款面向教育领域的AI+ SaaS 平台，支持多端访问（Web + 移动端），集成了课程管理、班级管理、电子书阅读、学习进度跟踪等核心教育功能，并通过 AI 智能助手、知识库、工作流、MCP和推荐系统提升学习体验。.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_ubanillx_novacloudedu_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ubanillx_novacloudedu_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ubanillx_novacloudedu_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ubanillx_novacloudedu_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ubanillx_novacloudedu_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ubanillx_novacloudedu_available",
    "ubanillx_novacloudedu_get_info",
    "ubanillx_novacloudedu_memory_add",
    "ubanillx_novacloudedu_memory_search",
    "ubanillx_novacloudedu_run",
]
