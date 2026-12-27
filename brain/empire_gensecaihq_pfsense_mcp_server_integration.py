"""Pfsense MCP Server integration for OKTIMAS (4603/550) — inference-serving.

Upstream : https://github.com/gensecaihq/pfsense-mcp-server
License  : MIT
Tier     : native-offline
Ops      : demo | capacity | quant_plan | config_review

What OKTIMAS does with it: MCP server for pfSense firewall management. Manage firewall rules, NAT, WireGuard/OpenVPN/IPsec VPNs, DNS, DHCP and diagnostics in natural language from Claude Desktop, Claude Code or any MCP client: 332 wire-format-verified tools for the…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4603, 'slug': 'gensecaihq/pfsense-mcp-server', 'name': 'Pfsense MCP Server', 'license': 'MIT', 'domain': 'inference-serving', 'summary': 'MCP server for pfSense firewall management. Manage firewall rules, NAT, WireGuard/OpenVPN/IPsec VPNs, DNS, DHCP and diagnostics in natural language from Claude Desktop, Claude Code or any MCP client: 332 wire-format-verified tools for the…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_gensecaihq_pfsense_mcp_server_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def gensecaihq_pfsense_mcp_server_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def gensecaihq_pfsense_mcp_server_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def gensecaihq_pfsense_mcp_server_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def gensecaihq_pfsense_mcp_server_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_gensecaihq_pfsense_mcp_server_available",
    "gensecaihq_pfsense_mcp_server_get_info",
    "gensecaihq_pfsense_mcp_server_memory_add",
    "gensecaihq_pfsense_mcp_server_memory_search",
    "gensecaihq_pfsense_mcp_server_run",
]
