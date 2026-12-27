"""Code Mode integration for OKTIMAS (433 · universal-tool-calling-protocol/code-mode) — mcp-host.

Upstream : https://github.com/universal-tool-calling-protocol/code-mode
License  : MPL-2.0
Tier     : native-offline
Ops      : demo | mcp_config | mcp_route | mcp_capability_check | mcp_gateway_plan

What OKTIMAS does with it: Plug-and-play library to enable agents to call MCP and UTCP tools via code execution. — MCP host config, routing and gateway planning.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'universal-tool-calling-protocol/code-mode', 'name': 'Code Mode', 'license': 'MPL-2.0', 'domain': 'mcp-host', 'summary': 'Plug-and-play library to enable agents to call MCP and UTCP tools via code execution. — MCP host config, routing and gateway planning.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Mozilla Public License 2.0', 'link_status': 'ok', 'user_num': 433, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/universal-tool-calling-protocol/code-mode', 'stars': 1790, 'language': 'TypeScript', 'size_kb': 198, 'default_branch': 'main', 'pushed_at': '2026-08-25T16:39:29Z', 'archived': False, 'w2': True, 'num': 10754}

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


def is_universal_tool_calling_protocol_code_mode_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def universal_tool_calling_protocol_code_mode_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def universal_tool_calling_protocol_code_mode_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def universal_tool_calling_protocol_code_mode_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def universal_tool_calling_protocol_code_mode_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_universal_tool_calling_protocol_code_mode_available", "universal_tool_calling_protocol_code_mode_get_info",
    "universal_tool_calling_protocol_code_mode_memory_add", "universal_tool_calling_protocol_code_mode_memory_search", "universal_tool_calling_protocol_code_mode_run",
]
