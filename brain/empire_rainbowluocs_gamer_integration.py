"""Gamer integration for OKTIMAS (473 · RainBowLuoCS/Gamer) — computer-use.

Upstream : https://github.com/RainBowLuoCS/Gamer
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | computer_plan | action_check | vision_budget

What OKTIMAS does with it: Official Implementation of Gamer: A Generalist Vision-Language-Action Foundation Model for Long-Horizon Real-Time Game Agents — computer-use task plans and screen-vision budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'RainBowLuoCS/Gamer', 'name': 'Gamer', 'license': 'Apache-2.0', 'domain': 'computer-use', 'summary': 'Official Implementation of Gamer: A Generalist Vision-Language-Action Foundation Model for Long-Horizon Real-Time Game Agents — computer-use task plans and screen-vision budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache License 2.0', 'link_status': 'ok', 'user_num': 473, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/RainBowLuoCS/Gamer', 'stars': 1741, 'language': '', 'size_kb': 94971, 'default_branch': 'main', 'pushed_at': '2026-11-16T05:39:21Z', 'archived': False, 'w2': True, 'num': 10794}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_rainbowluocs_gamer_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def rainbowluocs_gamer_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def rainbowluocs_gamer_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def rainbowluocs_gamer_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def rainbowluocs_gamer_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_rainbowluocs_gamer_available", "rainbowluocs_gamer_get_info",
    "rainbowluocs_gamer_memory_add", "rainbowluocs_gamer_memory_search", "rainbowluocs_gamer_run",
]
