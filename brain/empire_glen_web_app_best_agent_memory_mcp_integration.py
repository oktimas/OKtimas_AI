"""Best Agent Memory MCP integration for OKTIMAS (6779/550) — memory.

Upstream : https://github.com/Glen-Web-App/best-agent-memory-mcp
License  : CC0-1.0
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: Best Agent Memory MCP servers, ranked and compared: long-term memory for Claude Code, Codex, Cursor and any MCP client. Glen, Mem0, Supermemory, Zep, Hindsight, Basic Memory, claude-mem, Graphiti, Cognee, the official memory server and…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6779, 'slug': 'Glen-Web-App/best-agent-memory-mcp', 'name': 'Best Agent Memory MCP', 'license': 'CC0-1.0', 'domain': 'memory', 'summary': 'Best Agent Memory MCP servers, ranked and compared: long-term memory for Claude Code, Codex, Cursor and any MCP client. Glen, Mem0, Supermemory, Zep, Hindsight, Basic Memory, claude-mem, Graphiti, Cognee, the official memory server and…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Creative Commons Zero v1.0 Universal'}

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


def is_glen_web_app_best_agent_memory_mcp_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def glen_web_app_best_agent_memory_mcp_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def glen_web_app_best_agent_memory_mcp_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def glen_web_app_best_agent_memory_mcp_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def glen_web_app_best_agent_memory_mcp_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_glen_web_app_best_agent_memory_mcp_available",
    "glen_web_app_best_agent_memory_mcp_get_info",
    "glen_web_app_best_agent_memory_mcp_memory_add",
    "glen_web_app_best_agent_memory_mcp_memory_search",
    "glen_web_app_best_agent_memory_mcp_run",
]
