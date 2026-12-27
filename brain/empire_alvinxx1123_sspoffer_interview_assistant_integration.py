"""sspOffer Interview Assistant integration for OKTIMAS (5853/550) — rag-graph.

Upstream : https://github.com/alvinxx1123/sspOffer-interview-assistant
License  : MIT
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: AI 面试准备桌面端平台：Spring Boot + React + Electron + LangChain4j，支持面经 RAG、AI 模拟面试与 Function Calling。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5853, 'slug': 'alvinxx1123/sspOffer-interview-assistant', 'name': 'sspOffer Interview Assistant', 'license': 'MIT', 'domain': 'rag-graph', 'summary': 'AI 面试准备桌面端平台：Spring Boot + React + Electron + LangChain4j，支持面经 RAG、AI 模拟面试与 Function Calling。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_alvinxx1123_sspoffer_interview_assistant_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def alvinxx1123_sspoffer_interview_assistant_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def alvinxx1123_sspoffer_interview_assistant_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def alvinxx1123_sspoffer_interview_assistant_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def alvinxx1123_sspoffer_interview_assistant_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_alvinxx1123_sspoffer_interview_assistant_available",
    "alvinxx1123_sspoffer_interview_assistant_get_info",
    "alvinxx1123_sspoffer_interview_assistant_memory_add",
    "alvinxx1123_sspoffer_interview_assistant_memory_search",
    "alvinxx1123_sspoffer_interview_assistant_run",
]
