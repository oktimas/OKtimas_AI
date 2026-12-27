"""Opencalque integration for OKTIMAS (6403/550) — world-model.

Upstream : https://github.com/laurent512/opencalque
License  : MIT
Tier     : native-offline
Ops      : demo | rollout | mcts | compare

What OKTIMAS does with it: Open-source 2D architectural editor with a Figma-like interface, a local CLI, and practical workflows for humans and AI agents.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6403, 'slug': 'laurent512/opencalque', 'name': 'Opencalque', 'license': 'MIT', 'domain': 'world-model', 'summary': 'Open-source 2D architectural editor with a Figma-like interface, a local CLI, and practical workflows for humans and AI agents.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_laurent512_opencalque_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def laurent512_opencalque_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def laurent512_opencalque_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def laurent512_opencalque_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def laurent512_opencalque_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_laurent512_opencalque_available",
    "laurent512_opencalque_get_info",
    "laurent512_opencalque_memory_add",
    "laurent512_opencalque_memory_search",
    "laurent512_opencalque_run",
]
