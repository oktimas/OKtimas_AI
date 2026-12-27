"""MCP Remote integration for OKTIMAS (500 · punkpeye/mcp-remote) — mcp-host.

Upstream : https://github.com/punkpeye/mcp-remote
License  : MIT
Tier     : native-offline
Ops      : demo | mcp_config | mcp_route | mcp_capability_check | mcp_gateway_plan

What OKTIMAS does with it: Connect an MCP Client that only supports local (stdio) servers to a Remote MCP Server. — MCP host config, routing and gateway planning.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'punkpeye/mcp-remote', 'name': 'MCP Remote', 'license': 'MIT', 'domain': 'mcp-host', 'summary': 'Connect an MCP Client that only supports local (stdio) servers to a Remote MCP Server. — MCP host config, routing and gateway planning.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 500, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/punkpeye/mcp-remote', 'stars': 1711, 'language': 'TypeScript', 'size_kb': 1734, 'default_branch': 'main', 'pushed_at': '2026-12-17T06:51:02Z', 'archived': False, 'w2': True, 'num': 10821}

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


def is_punkpeye_mcp_remote_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def punkpeye_mcp_remote_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def punkpeye_mcp_remote_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def punkpeye_mcp_remote_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def punkpeye_mcp_remote_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_punkpeye_mcp_remote_available", "punkpeye_mcp_remote_get_info",
    "punkpeye_mcp_remote_memory_add", "punkpeye_mcp_remote_memory_search", "punkpeye_mcp_remote_run",
]
