"""MCP Email Server integration for OKTIMAS (3564/550) — rag-graph.

Upstream : https://github.com/Wh1isper/mcp-email-server
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: Local multi-account email MCP server (IMAP/SMTP) for Claude Desktop, Claude Code, Codex, Cursor & OpenClaw — connect Gmail, iCloud, Fastmail, Proton Mail Bridge, QQ & 163 Mail with private credential storage and allowlists.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3564, 'slug': 'Wh1isper/mcp-email-server', 'name': 'MCP Email Server', 'license': 'BSD-3-Clause', 'domain': 'rag-graph', 'summary': 'Local multi-account email MCP server (IMAP/SMTP) for Claude Desktop, Claude Code, Codex, Cursor & OpenClaw — connect Gmail, iCloud, Fastmail, Proton Mail Bridge, QQ & 163 Mail with private credential storage and allowlists.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD 3-Clause "New" or "Revised" License'}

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


def is_wh1isper_mcp_email_server_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def wh1isper_mcp_email_server_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def wh1isper_mcp_email_server_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def wh1isper_mcp_email_server_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def wh1isper_mcp_email_server_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_wh1isper_mcp_email_server_available",
    "wh1isper_mcp_email_server_get_info",
    "wh1isper_mcp_email_server_memory_add",
    "wh1isper_mcp_email_server_memory_search",
    "wh1isper_mcp_email_server_run",
]
