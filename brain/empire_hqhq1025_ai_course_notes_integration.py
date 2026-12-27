"""AI Course Notes integration for OKTIMAS (5756/550) — agent-architecture.

Upstream : https://github.com/hqhq1025/ai-course-notes
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 398 份 AI/LLM 中文讲义，支持在线阅读、PDF 下载和 LaTeX 源码查看 | Stanford CS336/CS224R/CS25 · Berkeley LLM Agents · 南京大学生成式软件工程 · 月球大叔 · 硅谷101 · 十字路口 · Agent 工程实践.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5756, 'slug': 'hqhq1025/ai-course-notes', 'name': 'AI Course Notes', 'license': 'NOASSERTION', 'domain': 'agent-architecture', 'summary': '398 份 AI/LLM 中文讲义，支持在线阅读、PDF 下载和 LaTeX 源码查看 | Stanford CS336/CS224R/CS25 · Berkeley LLM Agents · 南京大学生成式软件工程 · 月球大叔 · 硅谷101 · 十字路口 · Agent 工程实践.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_hqhq1025_ai_course_notes_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def hqhq1025_ai_course_notes_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def hqhq1025_ai_course_notes_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def hqhq1025_ai_course_notes_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def hqhq1025_ai_course_notes_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_hqhq1025_ai_course_notes_available",
    "hqhq1025_ai_course_notes_get_info",
    "hqhq1025_ai_course_notes_memory_add",
    "hqhq1025_ai_course_notes_memory_search",
    "hqhq1025_ai_course_notes_run",
]
