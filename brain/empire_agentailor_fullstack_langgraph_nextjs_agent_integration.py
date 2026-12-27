"""Fullstack Langgraph Nextjs Agent integration for OKTIMAS (7467/550) — memory.

Upstream : https://github.com/agentailor/fullstack-langgraph-nextjs-agent
License  : MIT
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: Production-ready Next.js template for building AI agents with LangGraph.js. Features MCP integration for dynamic tool loading, human-in-the-loop tool approval, persistent conversation memory with PostgreSQL, and real-time streaming…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7467, 'slug': 'agentailor/fullstack-langgraph-nextjs-agent', 'name': 'Fullstack Langgraph Nextjs Agent', 'license': 'MIT', 'domain': 'memory', 'summary': 'Production-ready Next.js template for building AI agents with LangGraph.js. Features MCP integration for dynamic tool loading, human-in-the-loop tool approval, persistent conversation memory with PostgreSQL, and real-time streaming…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_agentailor_fullstack_langgraph_nextjs_agent_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def agentailor_fullstack_langgraph_nextjs_agent_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def agentailor_fullstack_langgraph_nextjs_agent_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def agentailor_fullstack_langgraph_nextjs_agent_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def agentailor_fullstack_langgraph_nextjs_agent_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_agentailor_fullstack_langgraph_nextjs_agent_available",
    "agentailor_fullstack_langgraph_nextjs_agent_get_info",
    "agentailor_fullstack_langgraph_nextjs_agent_memory_add",
    "agentailor_fullstack_langgraph_nextjs_agent_memory_search",
    "agentailor_fullstack_langgraph_nextjs_agent_run",
]
