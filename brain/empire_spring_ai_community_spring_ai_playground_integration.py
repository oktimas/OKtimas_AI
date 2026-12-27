"""Spring AI Playground integration for OKTIMAS (6155/550) — rag-graph.

Upstream : https://github.com/spring-ai-community/spring-ai-playground
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: Safe local execution layer for AI agent tools. Your AI builds MCP tools that go live only after a test run passes, uses other MCP servers through a scanned proxy, and ships what passed as Docker MCP servers. Every call is recorded and can…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6155, 'slug': 'spring-ai-community/spring-ai-playground', 'name': 'Spring AI Playground', 'license': 'Apache-2.0', 'domain': 'rag-graph', 'summary': 'Safe local execution layer for AI agent tools. Your AI builds MCP tools that go live only after a test run passes, uses other MCP servers through a scanned proxy, and ships what passed as Docker MCP servers. Every call is recorded and can…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_spring_ai_community_spring_ai_playground_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def spring_ai_community_spring_ai_playground_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def spring_ai_community_spring_ai_playground_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def spring_ai_community_spring_ai_playground_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def spring_ai_community_spring_ai_playground_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_spring_ai_community_spring_ai_playground_available",
    "spring_ai_community_spring_ai_playground_get_info",
    "spring_ai_community_spring_ai_playground_memory_add",
    "spring_ai_community_spring_ai_playground_memory_search",
    "spring_ai_community_spring_ai_playground_run",
]
