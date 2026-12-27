"""Agent Java Offer integration for OKTIMAS (3811/550) — rag-graph.

Upstream : https://github.com/guoguo-tju/agent_java_offer
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: 公开的 Java 后端 / AI Agent / 系统设计 / 算法面试复习资料库.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3811, 'slug': 'guoguo-tju/agent_java_offer', 'name': 'Agent Java Offer', 'license': 'NOASSERTION', 'domain': 'rag-graph', 'summary': '公开的 Java 后端 / AI Agent / 系统设计 / 算法面试复习资料库.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_guoguo_tju_agent_java_offer_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def guoguo_tju_agent_java_offer_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def guoguo_tju_agent_java_offer_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def guoguo_tju_agent_java_offer_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def guoguo_tju_agent_java_offer_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_guoguo_tju_agent_java_offer_available",
    "guoguo_tju_agent_java_offer_get_info",
    "guoguo_tju_agent_java_offer_memory_add",
    "guoguo_tju_agent_java_offer_memory_search",
    "guoguo_tju_agent_java_offer_run",
]
