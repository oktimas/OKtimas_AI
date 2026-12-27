"""Three Ws integration for OKTIMAS (10185/550) — world-model.

Upstream : https://github.com/nirholas/three.ws
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | rollout | mcts | compare

What OKTIMAS does with it: Give your AI agent a 3D body: text or photo to rigged GLB avatars and 3D models through a free MCP server and Claude Code plugin, a one-tag Three.js embed, an LLM brain and a Solana wallet.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10185, 'slug': 'nirholas/three.ws', 'name': 'Three Ws', 'license': 'Apache-2.0', 'domain': 'world-model', 'summary': 'Give your AI agent a 3D body: text or photo to rigged GLB avatars and 3D models through a free MCP server and Claude Code plugin, a one-tag Three.js embed, an LLM brain and a Solana wallet.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_nirholas_three_ws_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def nirholas_three_ws_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def nirholas_three_ws_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def nirholas_three_ws_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def nirholas_three_ws_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_nirholas_three_ws_available",
    "nirholas_three_ws_get_info",
    "nirholas_three_ws_memory_add",
    "nirholas_three_ws_memory_search",
    "nirholas_three_ws_run",
]
