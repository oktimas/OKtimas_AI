"""Figma Console MCP integration for OKTIMAS (3047/550) — design-system.

Upstream : https://github.com/southleft/figma-console-mcp
License  : MIT
Tier     : native-offline
Ops      : demo | mcp_tool_surface | design_token_plan | component_audit | table_ui_plan | theme_contrast_check

What OKTIMAS does with it: Design system as an API: connect AI to Figma for extraction, creation and debugging.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3047, 'slug': 'southleft/figma-console-mcp', 'name': 'Figma Console MCP', 'license': 'MIT', 'domain': 'design-system', 'summary': 'Design system as an API: connect AI to Figma for extraction, creation and debugging.', 'extra_ops': ['mcp_tool_surface'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_southleft_figma_console_mcp_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def southleft_figma_console_mcp_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def southleft_figma_console_mcp_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def southleft_figma_console_mcp_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def southleft_figma_console_mcp_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_southleft_figma_console_mcp_available",
    "southleft_figma_console_mcp_get_info",
    "southleft_figma_console_mcp_memory_add",
    "southleft_figma_console_mcp_memory_search",
    "southleft_figma_console_mcp_run",
]
