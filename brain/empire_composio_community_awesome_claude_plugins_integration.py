"""Awesome Claude Plugins integration for OKTIMAS (222 · composio-community/awesome-claude-plugins) — catalog-registry.

Upstream : https://github.com/composio-community/awesome-claude-plugins
License  : unverified (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | catalog_search | catalog_entry | catalog_audit

What OKTIMAS does with it: A curated list of Plugins that let you extend Claude Code with custom commands, agents, hooks, and MCP servers through the plugin system. — catalog search, entry lookup and corpus audit.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'composio-community/awesome-claude-plugins', 'name': 'Awesome Claude Plugins', 'license': 'unverified', 'domain': 'catalog-registry', 'summary': 'A curated list of Plugins that let you extend Claude Code with custom commands, agents, hooks, and MCP servers through the plugin system. — catalog search, entry lookup and corpus audit.', 'extra_ops': [], 'license_verified': False, 'license_detail': 'no licence metadata and no LICENSE file', 'link_status': 'unknown', 'user_num': 222, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/composio-community/awesome-claude-plugins', 'stars': 2030, 'language': 'JavaScript', 'size_kb': 1957, 'default_branch': 'master', 'pushed_at': '2026-11-05T04:02:31Z', 'archived': False, 'w2': True, 'num': 10554}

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


def is_composio_community_awesome_claude_plugins_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def composio_community_awesome_claude_plugins_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def composio_community_awesome_claude_plugins_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def composio_community_awesome_claude_plugins_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def composio_community_awesome_claude_plugins_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_composio_community_awesome_claude_plugins_available", "composio_community_awesome_claude_plugins_get_info",
    "composio_community_awesome_claude_plugins_memory_add", "composio_community_awesome_claude_plugins_memory_search", "composio_community_awesome_claude_plugins_run",
]
