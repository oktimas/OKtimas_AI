"""Vircadia Native Core integration for OKTIMAS (12118/550) — world-model.

Upstream : https://github.com/vircadia/vircadia-native-core
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | rollout | mcts | compare

What OKTIMAS does with it: Vircadia open source agent-based metaverse ecosystem.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 12118, 'slug': 'vircadia/vircadia-native-core', 'name': 'Vircadia Native Core', 'license': 'NOASSERTION', 'domain': 'world-model', 'summary': 'Vircadia open source agent-based metaverse ecosystem.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_vircadia_vircadia_native_core_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def vircadia_vircadia_native_core_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def vircadia_vircadia_native_core_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def vircadia_vircadia_native_core_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def vircadia_vircadia_native_core_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_vircadia_vircadia_native_core_available",
    "vircadia_vircadia_native_core_get_info",
    "vircadia_vircadia_native_core_memory_add",
    "vircadia_vircadia_native_core_memory_search",
    "vircadia_vircadia_native_core_run",
]
