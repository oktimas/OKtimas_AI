"""Sketchcraft integration for OKTIMAS (10338/550) — world-model.

Upstream : https://github.com/jasonsutter87/sketchcraft
License  : MIT
Tier     : native-offline
Ops      : demo | rollout | mcts | compare

What OKTIMAS does with it: SketchCraft: free, open-source SketchUp alternative. Draw an outline. Push/Pull 3D modeler in Rust: desktop app, CLI and MCP server.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10338, 'slug': 'jasonsutter87/sketchcraft', 'name': 'Sketchcraft', 'license': 'MIT', 'domain': 'world-model', 'summary': 'SketchCraft: free, open-source SketchUp alternative. Draw an outline. Push/Pull 3D modeler in Rust: desktop app, CLI and MCP server.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_jasonsutter87_sketchcraft_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jasonsutter87_sketchcraft_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jasonsutter87_sketchcraft_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jasonsutter87_sketchcraft_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jasonsutter87_sketchcraft_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jasonsutter87_sketchcraft_available",
    "jasonsutter87_sketchcraft_get_info",
    "jasonsutter87_sketchcraft_memory_add",
    "jasonsutter87_sketchcraft_memory_search",
    "jasonsutter87_sketchcraft_run",
]
