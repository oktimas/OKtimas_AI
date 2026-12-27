"""Datagouv MCP integration for OKTIMAS (3158/550) — data-synthesis.

Upstream : https://github.com/datagouv/datagouv-mcp
License  : MIT
Tier     : native-offline
Ops      : demo | dataset_audit | filter | synthesize | dedup

What OKTIMAS does with it: Official data.gouv.fr Model Context Protocol (MCP) server that allows AI chatbots to search, explore, and analyze datasets from the French national Open Data platform, directly through conversation.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3158, 'slug': 'datagouv/datagouv-mcp', 'name': 'Datagouv MCP', 'license': 'MIT', 'domain': 'data-synthesis', 'summary': 'Official data.gouv.fr Model Context Protocol (MCP) server that allows AI chatbots to search, explore, and analyze datasets from the French national Open Data platform, directly through conversation.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_datagouv_datagouv_mcp_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def datagouv_datagouv_mcp_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def datagouv_datagouv_mcp_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def datagouv_datagouv_mcp_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def datagouv_datagouv_mcp_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_datagouv_datagouv_mcp_available",
    "datagouv_datagouv_mcp_get_info",
    "datagouv_datagouv_mcp_memory_add",
    "datagouv_datagouv_mcp_memory_search",
    "datagouv_datagouv_mcp_run",
]
