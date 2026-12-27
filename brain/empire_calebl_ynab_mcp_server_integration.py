"""Ynab MCP Server integration for OKTIMAS (6337/550) — prompt-optimization.

Upstream : https://github.com/calebl/ynab-mcp-server
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Open-source MCP server for YNAB: a balance forecast with its lowest point, recurring charges found in your history and a year in review, worked out in code. Try it on a made-up budget with no YNAB account (--sample). Read-only by default…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6337, 'slug': 'calebl/ynab-mcp-server', 'name': 'Ynab MCP Server', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'Open-source MCP server for YNAB: a balance forecast with its lowest point, recurring charges found in your history and a year in review, worked out in code. Try it on a made-up budget with no YNAB account (--sample). Read-only by default…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_calebl_ynab_mcp_server_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def calebl_ynab_mcp_server_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def calebl_ynab_mcp_server_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def calebl_ynab_mcp_server_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def calebl_ynab_mcp_server_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_calebl_ynab_mcp_server_available",
    "calebl_ynab_mcp_server_get_info",
    "calebl_ynab_mcp_server_memory_add",
    "calebl_ynab_mcp_server_memory_search",
    "calebl_ynab_mcp_server_run",
]
