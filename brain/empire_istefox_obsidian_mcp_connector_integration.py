"""Obsidian MCP Connector integration for OKTIMAS (6044/550) — rag-graph.

Upstream : https://github.com/istefox/obsidian-mcp-connector
License  : MIT
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: Your Obsidian vault, exposed to Claude, Codex, Cursor and any MCP client. Runs inside Obsidian, on-device semantic search, no cloud round-trip, no binary to download.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6044, 'slug': 'istefox/obsidian-mcp-connector', 'name': 'Obsidian MCP Connector', 'license': 'MIT', 'domain': 'rag-graph', 'summary': 'Your Obsidian vault, exposed to Claude, Codex, Cursor and any MCP client. Runs inside Obsidian, on-device semantic search, no cloud round-trip, no binary to download.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_istefox_obsidian_mcp_connector_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def istefox_obsidian_mcp_connector_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def istefox_obsidian_mcp_connector_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def istefox_obsidian_mcp_connector_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def istefox_obsidian_mcp_connector_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_istefox_obsidian_mcp_connector_available",
    "istefox_obsidian_mcp_connector_get_info",
    "istefox_obsidian_mcp_connector_memory_add",
    "istefox_obsidian_mcp_connector_memory_search",
    "istefox_obsidian_mcp_connector_run",
]
