"""Game Release Guard integration for OKTIMAS (6091/550) — rl-environment.

Upstream : https://github.com/huangzhuzhu75-bit/game-release-guard
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: Release hardening for Unity, Godot, Unreal, Cocos & GameMaker. Strip symbols, obfuscate builds, and protect game code & assets from unpacking.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6091, 'slug': 'huangzhuzhu75-bit/game-release-guard', 'name': 'Game Release Guard', 'license': 'NOASSERTION', 'domain': 'rl-environment', 'summary': 'Release hardening for Unity, Godot, Unreal, Cocos & GameMaker. Strip symbols, obfuscate builds, and protect game code & assets from unpacking.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_huangzhuzhu75_bit_game_release_guard_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def huangzhuzhu75_bit_game_release_guard_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def huangzhuzhu75_bit_game_release_guard_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def huangzhuzhu75_bit_game_release_guard_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def huangzhuzhu75_bit_game_release_guard_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_huangzhuzhu75_bit_game_release_guard_available",
    "huangzhuzhu75_bit_game_release_guard_get_info",
    "huangzhuzhu75_bit_game_release_guard_memory_add",
    "huangzhuzhu75_bit_game_release_guard_memory_search",
    "huangzhuzhu75_bit_game_release_guard_run",
]
