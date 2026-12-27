"""Smithery CLI integration for OKTIMAS (1245/550) — mcp-host.

Upstream : https://github.com/smithery-ai/cli
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | mcp_config | mcp_capability_check | mcp_route | mcp_gateway_plan

What OKTIMAS does with it: CLI to install, run and publish MCP servers from the Smithery registry.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1245, 'slug': 'smithery-ai/cli', 'name': 'Smithery CLI', 'license': 'AGPL-3.0', 'domain': 'mcp-host', 'summary': 'CLI to install, run and publish MCP servers from the Smithery registry.', 'extra_ops': ['mcp_config', 'mcp_capability_check'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE)'}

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


def is_smithery_ai_cli_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def smithery_ai_cli_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def smithery_ai_cli_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def smithery_ai_cli_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def smithery_ai_cli_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_smithery_ai_cli_available",
    "smithery_ai_cli_get_info",
    "smithery_ai_cli_memory_add",
    "smithery_ai_cli_memory_search",
    "smithery_ai_cli_run",
]
