"""Create Retro Game Kr Patch integration for OKTIMAS (5824/550) — rl-environment.

Upstream : https://github.com/mcpads/create-retro-game-kr-patch
License  : MIT
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: 레트로 게임 한글 패치 제작 전 파이프라인 에이전트 스킬 · Agent skill for end-to-end Korean (Hangul) fan-translation patches for retro games.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5824, 'slug': 'mcpads/create-retro-game-kr-patch', 'name': 'Create Retro Game Kr Patch', 'license': 'MIT', 'domain': 'rl-environment', 'summary': '레트로 게임 한글 패치 제작 전 파이프라인 에이전트 스킬 · Agent skill for end-to-end Korean (Hangul) fan-translation patches for retro games.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_mcpads_create_retro_game_kr_patch_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mcpads_create_retro_game_kr_patch_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mcpads_create_retro_game_kr_patch_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mcpads_create_retro_game_kr_patch_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mcpads_create_retro_game_kr_patch_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mcpads_create_retro_game_kr_patch_available",
    "mcpads_create_retro_game_kr_patch_get_info",
    "mcpads_create_retro_game_kr_patch_memory_add",
    "mcpads_create_retro_game_kr_patch_memory_search",
    "mcpads_create_retro_game_kr_patch_run",
]
