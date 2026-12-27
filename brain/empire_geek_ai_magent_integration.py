"""MAgent integration for OKTIMAS (443 · geek-ai/MAgent) — rl-environment.

Upstream : https://github.com/geek-ai/MAgent
License  : MIT
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: A Platform for Many-Agent Reinforcement Learning — episode stats, comparisons and rollouts.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'geek-ai/MAgent', 'name': 'MAgent', 'license': 'MIT', 'domain': 'rl-environment', 'summary': 'A Platform for Many-Agent Reinforcement Learning — episode stats, comparisons and rollouts.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 443, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/geek-ai/MAgent', 'stars': 1764, 'language': 'Python', 'size_kb': 9851, 'default_branch': 'master', 'pushed_at': '2022-10-22T00:21:27Z', 'archived': False, 'w2': True, 'num': 10764}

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


def is_geek_ai_magent_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def geek_ai_magent_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def geek_ai_magent_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def geek_ai_magent_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def geek_ai_magent_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_geek_ai_magent_available", "geek_ai_magent_get_info",
    "geek_ai_magent_memory_add", "geek_ai_magent_memory_search", "geek_ai_magent_run",
]
