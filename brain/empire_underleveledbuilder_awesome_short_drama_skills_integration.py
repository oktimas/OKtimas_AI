"""awesome-short-drama-skills integration for OKTIMAS (26/463) — agent-skills.

Upstream : https://github.com/UnderleveledBuilder/awesome-short-drama-skills
License  : CC0-1.0 (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | skill_plan | skill_manifest_check | skill_token_budget | skill_matrix

What OKTIMAS does with it: awesome-short-drama-skills (UnderleveledBuilder) — skill package plan, SKILL.md trigger check and context budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared impl module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9808, 'slug': 'UnderleveledBuilder/awesome-short-drama-skills', 'name': 'awesome-short-drama-skills', 'license': 'CC0-1.0', 'domain': 'agent-skills', 'summary': 'awesome-short-drama-skills (UnderleveledBuilder) — skill package plan, SKILL.md trigger check and context budget.', 'extra_ops': [], 'link_status': 'ok', 'license_verified': False, 'license_source': 'api-metadata', 'license_detail': '', 'user_num': 26, 'list_id': '650n', 'source': 'user list 650n (2026-12-19)', 'flag': '', 'resolution': 'direct', 'url': 'https://github.com/UnderleveledBuilder/awesome-short-drama-skills'}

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
    "license_source": SPEC.get("license_source", "none"),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_underleveledbuilder_awesome_short_drama_skills_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def underleveledbuilder_awesome_short_drama_skills_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def underleveledbuilder_awesome_short_drama_skills_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def underleveledbuilder_awesome_short_drama_skills_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def underleveledbuilder_awesome_short_drama_skills_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_underleveledbuilder_awesome_short_drama_skills_available",
    "underleveledbuilder_awesome_short_drama_skills_get_info",
    "underleveledbuilder_awesome_short_drama_skills_memory_add",
    "underleveledbuilder_awesome_short_drama_skills_memory_search",
    "underleveledbuilder_awesome_short_drama_skills_run",
]
