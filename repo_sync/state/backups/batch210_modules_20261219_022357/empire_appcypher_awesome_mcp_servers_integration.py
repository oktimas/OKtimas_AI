"""awesome-mcp-servers integration for OKTIMAS (46/18) — mcp-server.

Upstream : https://github.com/appcypher/awesome-mcp-servers
License  : unverified (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | mcp_tool_surface | mcp_risk_review | mcp_args_plan

What OKTIMAS does with it: awesome-mcp-servers (appcypher, archived) — curated MCP server catalogue: tool surface review, risk review and argument plan. Upstream states no licence, so this row is attribution-only: no upstream text or code is copied.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engines (brain/empire_engines.py);
no upstream source is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8956, 'slug': 'appcypher/awesome-mcp-servers', 'name': 'awesome-mcp-servers', 'license': 'unverified', 'domain': 'mcp-server', 'summary': 'awesome-mcp-servers (appcypher, archived) — curated MCP server catalogue: tool surface review, risk review and argument plan. Upstream states no licence, so this row is attribution-only: no upstream text or code is copied.', 'extra_ops': [], 'link_status': 'ok', 'license_verified': False, 'license_source': 'none', 'license_detail': 'no LICENSE file at HEAD on GitHub', 'license_evidence': 'https://api.github.com/repos/appcypher/awesome-mcp-servers', 'user_num': 46, 'list_id': '210', 'source': 'user list 210 (2026-12-16)', 'flag': '', 'resolution': 'direct', 'url': 'https://github.com/appcypher/awesome-mcp-servers'}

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
    "license_evidence": SPEC.get("license_evidence", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_appcypher_awesome_mcp_servers_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def appcypher_awesome_mcp_servers_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def appcypher_awesome_mcp_servers_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def appcypher_awesome_mcp_servers_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def appcypher_awesome_mcp_servers_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_appcypher_awesome_mcp_servers_available",
    "appcypher_awesome_mcp_servers_get_info",
    "appcypher_awesome_mcp_servers_memory_add",
    "appcypher_awesome_mcp_servers_memory_search",
    "appcypher_awesome_mcp_servers_run",
]
