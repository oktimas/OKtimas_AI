"""mcp-agent integration for OKTIMAS (1242/550) — mcp-host.

Upstream : https://github.com/lastmile-ai/mcp-agent
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | mcp_route | mcp_capability_check | mcp_config | mcp_gateway_plan

What OKTIMAS does with it: Framework for building agents on MCP with composable workflows and durable execution patterns.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1242, 'slug': 'lastmile-ai/mcp-agent', 'name': 'mcp-agent', 'license': 'Apache-2.0', 'domain': 'mcp-host', 'summary': 'Framework for building agents on MCP with composable workflows and durable execution patterns.', 'extra_ops': ['mcp_route', 'mcp_capability_check'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_lastmile_ai_mcp_agent_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def lastmile_ai_mcp_agent_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def lastmile_ai_mcp_agent_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def lastmile_ai_mcp_agent_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def lastmile_ai_mcp_agent_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_lastmile_ai_mcp_agent_available",
    "lastmile_ai_mcp_agent_get_info",
    "lastmile_ai_mcp_agent_memory_add",
    "lastmile_ai_mcp_agent_memory_search",
    "lastmile_ai_mcp_agent_run",
]
