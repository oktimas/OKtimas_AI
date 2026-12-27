"""Cheatengine MCP Bridge integration for OKTIMAS (316 · miscusi-peek/cheatengine-mcp-bridge) — reverse-engineering.

Upstream : https://github.com/miscusi-peek/cheatengine-mcp-bridge
License  : MIT
Tier     : native-offline
Ops      : demo | re_session_plan | re_binary_check | re_budget

What OKTIMAS does with it: Connect your favorite AI agents directly to Cheat Engine via MCP. Automate reverse engineering, pointer scanning, and memory analysis using natural language. — RE session plans, binary checks and budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'miscusi-peek/cheatengine-mcp-bridge', 'name': 'Cheatengine MCP Bridge', 'license': 'MIT', 'domain': 'reverse-engineering', 'summary': 'Connect your favorite AI agents directly to Cheat Engine via MCP. Automate reverse engineering, pointer scanning, and memory analysis using natural language. — RE session plans, binary checks and budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 316, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/miscusi-peek/cheatengine-mcp-bridge', 'stars': 1929, 'language': 'Lua', 'size_kb': 530, 'default_branch': 'main', 'pushed_at': '2026-08-14T08:14:14Z', 'archived': False, 'w2': True, 'num': 10642}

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


def is_miscusi_peek_cheatengine_mcp_bridge_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def miscusi_peek_cheatengine_mcp_bridge_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def miscusi_peek_cheatengine_mcp_bridge_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def miscusi_peek_cheatengine_mcp_bridge_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def miscusi_peek_cheatengine_mcp_bridge_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_miscusi_peek_cheatengine_mcp_bridge_available", "miscusi_peek_cheatengine_mcp_bridge_get_info",
    "miscusi_peek_cheatengine_mcp_bridge_memory_add", "miscusi_peek_cheatengine_mcp_bridge_memory_search", "miscusi_peek_cheatengine_mcp_bridge_run",
]
