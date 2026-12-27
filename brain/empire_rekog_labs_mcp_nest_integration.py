"""MCP Nest integration for OKTIMAS (3603/550) — prompt-optimization.

Upstream : https://github.com/rekog-labs/MCP-Nest
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: A NestJS module to effortlessly create Model Context Protocol (MCP) servers for exposing AI tools, resources, and prompts.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3603, 'slug': 'rekog-labs/MCP-Nest', 'name': 'MCP Nest', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'A NestJS module to effortlessly create Model Context Protocol (MCP) servers for exposing AI tools, resources, and prompts.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_rekog_labs_mcp_nest_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def rekog_labs_mcp_nest_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def rekog_labs_mcp_nest_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def rekog_labs_mcp_nest_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def rekog_labs_mcp_nest_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_rekog_labs_mcp_nest_available",
    "rekog_labs_mcp_nest_get_info",
    "rekog_labs_mcp_nest_memory_add",
    "rekog_labs_mcp_nest_memory_search",
    "rekog_labs_mcp_nest_run",
]
