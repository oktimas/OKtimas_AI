"""Awesome MCP Servers integration for OKTIMAS (7107/550) — agent-architecture.

Upstream : https://github.com/ever-works/awesome-mcp-servers
License  : CC-BY-SA-4.0
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: A curated list of the best MCP Servers, featuring top solutions, libraries, tools, and more. - https://mcpserver.ever.works.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7107, 'slug': 'ever-works/awesome-mcp-servers', 'name': 'Awesome MCP Servers', 'license': 'CC-BY-SA-4.0', 'domain': 'agent-architecture', 'summary': 'A curated list of the best MCP Servers, featuring top solutions, libraries, tools, and more. - https://mcpserver.ever.works.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Creative Commons Attribution Share Alike 4.0 International'}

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


def is_ever_works_awesome_mcp_servers_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ever_works_awesome_mcp_servers_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ever_works_awesome_mcp_servers_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ever_works_awesome_mcp_servers_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ever_works_awesome_mcp_servers_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ever_works_awesome_mcp_servers_available",
    "ever_works_awesome_mcp_servers_get_info",
    "ever_works_awesome_mcp_servers_memory_add",
    "ever_works_awesome_mcp_servers_memory_search",
    "ever_works_awesome_mcp_servers_run",
]
