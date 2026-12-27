"""MCP Inspector integration for OKTIMAS (1236/550) — mcp-host.

Upstream : https://github.com/modelcontextprotocol/inspector
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | mcp_config | mcp_tool_surface | mcp_route | mcp_capability_check | mcp_gateway_plan

What OKTIMAS does with it: Interactive inspector that connects to an MCP server, lists its tools/resources/prompts and lets you call them by hand.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1236, 'slug': 'modelcontextprotocol/inspector', 'name': 'MCP Inspector', 'license': 'Apache-2.0', 'domain': 'mcp-host', 'summary': 'Interactive inspector that connects to an MCP server, lists its tools/resources/prompts and lets you call them by hand.', 'extra_ops': ['mcp_config', 'mcp_tool_surface'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_modelcontextprotocol_inspector_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def modelcontextprotocol_inspector_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def modelcontextprotocol_inspector_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def modelcontextprotocol_inspector_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def modelcontextprotocol_inspector_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_modelcontextprotocol_inspector_available",
    "modelcontextprotocol_inspector_get_info",
    "modelcontextprotocol_inspector_memory_add",
    "modelcontextprotocol_inspector_memory_search",
    "modelcontextprotocol_inspector_run",
]
