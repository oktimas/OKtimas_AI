"""SkyRoads Codex integration for OKTIMAS (6955/550) — rl-environment.

Upstream : https://github.com/ammaarreshi/SkyRoads-Codex
License  : unverified
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: Reverse engineering a DOS game with no source code using Codex 5.4.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6955, 'slug': 'ammaarreshi/SkyRoads-Codex', 'name': 'SkyRoads Codex', 'license': 'unverified', 'domain': 'rl-environment', 'summary': 'Reverse engineering a DOS game with no source code using Codex 5.4.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_ammaarreshi_skyroads_codex_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ammaarreshi_skyroads_codex_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ammaarreshi_skyroads_codex_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ammaarreshi_skyroads_codex_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ammaarreshi_skyroads_codex_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ammaarreshi_skyroads_codex_available",
    "ammaarreshi_skyroads_codex_get_info",
    "ammaarreshi_skyroads_codex_memory_add",
    "ammaarreshi_skyroads_codex_memory_search",
    "ammaarreshi_skyroads_codex_run",
]
