"""Terraform MCP Server integration for OKTIMAS (1256/550) — mcp-server.

Upstream : https://github.com/hashicorp/terraform-mcp-server
License  : MPL-2.0
Tier     : native-offline
Ops      : demo | mcp_tool_surface | mcp_risk_review | mcp_args_plan

What OKTIMAS does with it: Exposes Terraform registry/provider documentation and module inspection as MCP tools.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1256, 'slug': 'hashicorp/terraform-mcp-server', 'name': 'Terraform MCP Server', 'license': 'MPL-2.0', 'domain': 'mcp-server', 'summary': 'Exposes Terraform registry/provider documentation and module inspection as MCP tools.', 'extra_ops': ['mcp_tool_surface', 'mcp_risk_review'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MPL-2.0 (read from LICENSE)'}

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


def is_hashicorp_terraform_mcp_server_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def hashicorp_terraform_mcp_server_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def hashicorp_terraform_mcp_server_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def hashicorp_terraform_mcp_server_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def hashicorp_terraform_mcp_server_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_hashicorp_terraform_mcp_server_available",
    "hashicorp_terraform_mcp_server_get_info",
    "hashicorp_terraform_mcp_server_memory_add",
    "hashicorp_terraform_mcp_server_memory_search",
    "hashicorp_terraform_mcp_server_run",
]
