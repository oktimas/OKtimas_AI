"""Minecraft MCP Server integration for OKTIMAS (3667/550) — rl-environment.

Upstream : https://github.com/yuniko-software/minecraft-mcp-server
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: A Minecraft MCP Server powered by Mineflayer API. It allows to control a Minecraft character in real-time, allowing AI assistants to build structures, explore the world, and interact with the game environment through natural language…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3667, 'slug': 'yuniko-software/minecraft-mcp-server', 'name': 'Minecraft MCP Server', 'license': 'Apache-2.0', 'domain': 'rl-environment', 'summary': 'A Minecraft MCP Server powered by Mineflayer API. It allows to control a Minecraft character in real-time, allowing AI assistants to build structures, explore the world, and interact with the game environment through natural language…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_yuniko_software_minecraft_mcp_server_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def yuniko_software_minecraft_mcp_server_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def yuniko_software_minecraft_mcp_server_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def yuniko_software_minecraft_mcp_server_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def yuniko_software_minecraft_mcp_server_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_yuniko_software_minecraft_mcp_server_available",
    "yuniko_software_minecraft_mcp_server_get_info",
    "yuniko_software_minecraft_mcp_server_memory_add",
    "yuniko_software_minecraft_mcp_server_memory_search",
    "yuniko_software_minecraft_mcp_server_run",
]
