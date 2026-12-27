"""Dive integration for OKTIMAS (390 · OpenAgentPlatform/Dive) — mcp-host.

Upstream : https://github.com/OpenAgentPlatform/Dive
License  : MIT
Tier     : native-offline
Ops      : demo | mcp_config | mcp_route | mcp_capability_check | mcp_gateway_plan

What OKTIMAS does with it: Dive is an open-source MCP Host Desktop Application that seamlessly integrates with any LLMs supporting function calling capabilities. — MCP host config, routing and gateway planning.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'OpenAgentPlatform/Dive', 'name': 'Dive', 'license': 'MIT', 'domain': 'mcp-host', 'summary': 'Dive is an open-source MCP Host Desktop Application that seamlessly integrates with any LLMs supporting function calling capabilities. — MCP host config, routing and gateway planning.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 390, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/OpenAgentPlatform/Dive', 'stars': 1825, 'language': 'TypeScript', 'size_kb': 28890, 'default_branch': 'main', 'pushed_at': '2026-12-17T19:42:29Z', 'archived': False, 'w2': True, 'num': 10714}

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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_openagentplatform_dive_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def openagentplatform_dive_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def openagentplatform_dive_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def openagentplatform_dive_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def openagentplatform_dive_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_openagentplatform_dive_available", "openagentplatform_dive_get_info",
    "openagentplatform_dive_memory_add", "openagentplatform_dive_memory_search", "openagentplatform_dive_run",
]
