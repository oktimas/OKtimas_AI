"""firecrawl-mcp-server integration for OKTIMAS (5784/550) — mcp-server.

Upstream : https://github.com/firecrawl/firecrawl-mcp-server
License  : MIT
Tier     : native-offline
Ops      : demo | mcp_tool_surface | mcp_risk_review | mcp_args_plan

What OKTIMAS does with it: Firecrawl-mcp-server (firecrawl) — MCP server scoping, tool catalogue and transport planning.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5784, 'slug': 'firecrawl/firecrawl-mcp-server', 'name': 'firecrawl-mcp-server', 'license': 'MIT', 'domain': 'mcp-server', 'summary': 'Firecrawl-mcp-server (firecrawl) — MCP server scoping, tool catalogue and transport planning.', 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_firecrawl_firecrawl_mcp_server_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def firecrawl_firecrawl_mcp_server_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def firecrawl_firecrawl_mcp_server_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def firecrawl_firecrawl_mcp_server_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def firecrawl_firecrawl_mcp_server_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_firecrawl_firecrawl_mcp_server_available",
    "firecrawl_firecrawl_mcp_server_get_info",
    "firecrawl_firecrawl_mcp_server_memory_add",
    "firecrawl_firecrawl_mcp_server_memory_search",
    "firecrawl_firecrawl_mcp_server_run",
]
