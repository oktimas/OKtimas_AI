"""MCP Server Macos Use integration for OKTIMAS (11328/550) — agent-architecture.

Upstream : https://github.com/mediar-ai/mcp-server-macos-use
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: AI agent that controls computer with OS-level tools, MCP compatible, works with any model.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 11328, 'slug': 'mediar-ai/mcp-server-macos-use', 'name': 'MCP Server Macos Use', 'license': 'NOASSERTION', 'domain': 'agent-architecture', 'summary': 'AI agent that controls computer with OS-level tools, MCP compatible, works with any model.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_mediar_ai_mcp_server_macos_use_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mediar_ai_mcp_server_macos_use_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mediar_ai_mcp_server_macos_use_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mediar_ai_mcp_server_macos_use_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mediar_ai_mcp_server_macos_use_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mediar_ai_mcp_server_macos_use_available",
    "mediar_ai_mcp_server_macos_use_get_info",
    "mediar_ai_mcp_server_macos_use_memory_add",
    "mediar_ai_mcp_server_macos_use_memory_search",
    "mediar_ai_mcp_server_macos_use_run",
]
