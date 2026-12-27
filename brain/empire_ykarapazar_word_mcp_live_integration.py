"""Word MCP Live integration for OKTIMAS (10198/550) — agent-architecture.

Upstream : https://github.com/ykarapazar/word-mcp-live
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: The only MCP server that edits Word documents while they're open — 114 tools, live editing, tracked changes, per-action undo.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10198, 'slug': 'ykarapazar/word-mcp-live', 'name': 'Word MCP Live', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': "The only MCP server that edits Word documents while they're open — 114 tools, live editing, tracked changes, per-action undo.", 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_ykarapazar_word_mcp_live_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ykarapazar_word_mcp_live_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ykarapazar_word_mcp_live_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ykarapazar_word_mcp_live_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ykarapazar_word_mcp_live_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ykarapazar_word_mcp_live_available",
    "ykarapazar_word_mcp_live_get_info",
    "ykarapazar_word_mcp_live_memory_add",
    "ykarapazar_word_mcp_live_memory_search",
    "ykarapazar_word_mcp_live_run",
]
