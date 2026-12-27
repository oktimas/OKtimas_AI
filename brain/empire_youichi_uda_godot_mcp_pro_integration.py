"""Godot MCP Pro integration for OKTIMAS (3962/550) — rl-environment.

Upstream : https://github.com/youichi-uda/godot-mcp-pro
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: Let your AI assistant work in the Godot 4 editor: build scenes, write scripts, run and playtest the game. Free Edition with 63 MCP tools for Claude Code, Codex, Cursor and more; the full version ($15 once) has 207, with bug replay, tests…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3962, 'slug': 'youichi-uda/godot-mcp-pro', 'name': 'Godot MCP Pro', 'license': 'NOASSERTION', 'domain': 'rl-environment', 'summary': 'Let your AI assistant work in the Godot 4 editor: build scenes, write scripts, run and playtest the game. Free Edition with 63 MCP tools for Claude Code, Codex, Cursor and more; the full version ($15 once) has 207, with bug replay, tests…', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_youichi_uda_godot_mcp_pro_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def youichi_uda_godot_mcp_pro_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def youichi_uda_godot_mcp_pro_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def youichi_uda_godot_mcp_pro_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def youichi_uda_godot_mcp_pro_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_youichi_uda_godot_mcp_pro_available",
    "youichi_uda_godot_mcp_pro_get_info",
    "youichi_uda_godot_mcp_pro_memory_add",
    "youichi_uda_godot_mcp_pro_memory_search",
    "youichi_uda_godot_mcp_pro_run",
]
