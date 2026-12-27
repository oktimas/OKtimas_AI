"""Awesome AI Game Dev Tools integration for OKTIMAS (5866/550) — rl-environment.

Upstream : https://github.com/SubmitGame/awesome-ai-game-dev-tools
License  : CC0-1.0
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: Open-source AI tools for making games, and for decompiling, remixing and mashing up games you own. 100+ stars, active in the last year, refreshed daily.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5866, 'slug': 'SubmitGame/awesome-ai-game-dev-tools', 'name': 'Awesome AI Game Dev Tools', 'license': 'CC0-1.0', 'domain': 'rl-environment', 'summary': 'Open-source AI tools for making games, and for decompiling, remixing and mashing up games you own. 100+ stars, active in the last year, refreshed daily.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Creative Commons Zero v1.0 Universal'}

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


def is_submitgame_awesome_ai_game_dev_tools_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def submitgame_awesome_ai_game_dev_tools_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def submitgame_awesome_ai_game_dev_tools_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def submitgame_awesome_ai_game_dev_tools_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def submitgame_awesome_ai_game_dev_tools_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_submitgame_awesome_ai_game_dev_tools_available",
    "submitgame_awesome_ai_game_dev_tools_get_info",
    "submitgame_awesome_ai_game_dev_tools_memory_add",
    "submitgame_awesome_ai_game_dev_tools_memory_search",
    "submitgame_awesome_ai_game_dev_tools_run",
]
