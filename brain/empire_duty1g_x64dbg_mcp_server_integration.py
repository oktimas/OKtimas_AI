"""x64dbg-mcp-server integration for OKTIMAS (207/463) — mcp-server.

Upstream : https://github.com/duty1g/x64dbg-mcp-server
License  : MIT (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | mcp_tool_surface | mcp_risk_review | mcp_args_plan

What OKTIMAS does with it: x64dbg-mcp-server (duty1g) — MCP server plan, tool schema check and call budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared impl module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9972, 'slug': 'duty1g/x64dbg-mcp-server', 'name': 'x64dbg-mcp-server', 'license': 'MIT', 'domain': 'mcp-server', 'summary': 'x64dbg-mcp-server (duty1g) — MCP server plan, tool schema check and call budget.', 'extra_ops': [], 'link_status': 'ok', 'license_verified': False, 'license_source': 'api-metadata', 'license_detail': '', 'user_num': 207, 'list_id': '650n', 'source': 'user list 650n (2026-12-19)', 'flag': '', 'resolution': 'direct', 'url': 'https://github.com/duty1g/x64dbg-mcp-server'}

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
    "license_source": SPEC.get("license_source", "none"),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_duty1g_x64dbg_mcp_server_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def duty1g_x64dbg_mcp_server_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def duty1g_x64dbg_mcp_server_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def duty1g_x64dbg_mcp_server_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def duty1g_x64dbg_mcp_server_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_duty1g_x64dbg_mcp_server_available",
    "duty1g_x64dbg_mcp_server_get_info",
    "duty1g_x64dbg_mcp_server_memory_add",
    "duty1g_x64dbg_mcp_server_memory_search",
    "duty1g_x64dbg_mcp_server_run",
]
