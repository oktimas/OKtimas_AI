"""Reddit MCP Server integration for OKTIMAS (11197/550) — agent-architecture.

Upstream : https://github.com/jordanburke/reddit-mcp-server
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Reddit MCP server: browse subreddits, search posts, read comment threads and user history, and create, edit or delete posts and replies. Works keyless with no API key (Arctic Shift archive), or with OAuth for full live access.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 11197, 'slug': 'jordanburke/reddit-mcp-server', 'name': 'Reddit MCP Server', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'Reddit MCP server: browse subreddits, search posts, read comment threads and user history, and create, edit or delete posts and replies. Works keyless with no API key (Arctic Shift archive), or with OAuth for full live access.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_jordanburke_reddit_mcp_server_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jordanburke_reddit_mcp_server_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jordanburke_reddit_mcp_server_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jordanburke_reddit_mcp_server_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jordanburke_reddit_mcp_server_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jordanburke_reddit_mcp_server_available",
    "jordanburke_reddit_mcp_server_get_info",
    "jordanburke_reddit_mcp_server_memory_add",
    "jordanburke_reddit_mcp_server_memory_search",
    "jordanburke_reddit_mcp_server_run",
]
