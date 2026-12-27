"""Experience Engine Skill integration for OKTIMAS (4615/550) — rl-environment.

Upstream : https://github.com/Justin-sky/experience-engine-skill
License  : MIT
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: The Game Design Constitution for AI Agents in the Post-Game-Dev Era — distilled from Designing Games (《体验引擎》). One-line install for Claude Code, Cursor, Codex, Antigravity & 40+ agents.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4615, 'slug': 'Justin-sky/experience-engine-skill', 'name': 'Experience Engine Skill', 'license': 'MIT', 'domain': 'rl-environment', 'summary': 'The Game Design Constitution for AI Agents in the Post-Game-Dev Era — distilled from Designing Games (《体验引擎》). One-line install for Claude Code, Cursor, Codex, Antigravity & 40+ agents.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_justin_sky_experience_engine_skill_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def justin_sky_experience_engine_skill_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def justin_sky_experience_engine_skill_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def justin_sky_experience_engine_skill_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def justin_sky_experience_engine_skill_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_justin_sky_experience_engine_skill_available",
    "justin_sky_experience_engine_skill_get_info",
    "justin_sky_experience_engine_skill_memory_add",
    "justin_sky_experience_engine_skill_memory_search",
    "justin_sky_experience_engine_skill_run",
]
