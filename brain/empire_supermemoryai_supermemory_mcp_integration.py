"""Supermemory MCP integration for OKTIMAS (469 · supermemoryai/supermemory-mcp) — memory.

Upstream : https://github.com/supermemoryai/supermemory-mcp
License  : MIT
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: Your memories are in ChatGPT... But nowhere else. Universal Memory MCP makes your memories available to every single LLM. No logins or paywall. One command to set it up. — memory ranking, chunking and temporal recall.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'supermemoryai/supermemory-mcp', 'name': 'Supermemory MCP', 'license': 'MIT', 'domain': 'memory', 'summary': 'Your memories are in ChatGPT... But nowhere else. Universal Memory MCP makes your memories available to every single LLM. No logins or paywall. One command to set it up. — memory ranking, chunking and temporal recall.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 469, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/supermemoryai/supermemory-mcp', 'stars': 1739, 'language': 'TypeScript', 'size_kb': 417, 'default_branch': 'master', 'pushed_at': '2026-12-09T00:57:50Z', 'archived': False, 'w2': True, 'num': 10790}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_supermemoryai_supermemory_mcp_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def supermemoryai_supermemory_mcp_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def supermemoryai_supermemory_mcp_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def supermemoryai_supermemory_mcp_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def supermemoryai_supermemory_mcp_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_supermemoryai_supermemory_mcp_available", "supermemoryai_supermemory_mcp_get_info",
    "supermemoryai_supermemory_mcp_memory_add", "supermemoryai_supermemory_mcp_memory_search", "supermemoryai_supermemory_mcp_run",
]
