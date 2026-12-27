"""Comfy Pilot integration for OKTIMAS (5874/550) — world-model.

Upstream : https://github.com/ConstantineB6/comfy-pilot
License  : MIT
Tier     : native-offline
Ops      : demo | rollout | mcts | compare

What OKTIMAS does with it: MCP server + embedded terminal that lets Claude Code see and edit your ComfyUI workflows.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5874, 'slug': 'ConstantineB6/comfy-pilot', 'name': 'Comfy Pilot', 'license': 'MIT', 'domain': 'world-model', 'summary': 'MCP server + embedded terminal that lets Claude Code see and edit your ComfyUI workflows.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_constantineb6_comfy_pilot_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def constantineb6_comfy_pilot_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def constantineb6_comfy_pilot_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def constantineb6_comfy_pilot_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def constantineb6_comfy_pilot_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_constantineb6_comfy_pilot_available",
    "constantineb6_comfy_pilot_get_info",
    "constantineb6_comfy_pilot_memory_add",
    "constantineb6_comfy_pilot_memory_search",
    "constantineb6_comfy_pilot_run",
]
