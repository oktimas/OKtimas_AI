"""Skills Best Practices integration for OKTIMAS (9 · mgechev/skills-best-practices) — agent-skills.

Upstream : https://github.com/mgechev/skills-best-practices
License  : unverified (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | skill_plan | skill_manifest_check | skill_token_budget | skill_matrix

What OKTIMAS does with it: Write professional-grade skills for agents, validate them using LLMs, and maintain a lean context window. — agent-skill manifest checks, trigger planning and context budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'mgechev/skills-best-practices', 'name': 'Skills Best Practices', 'license': 'unverified', 'domain': 'agent-skills', 'summary': 'Write professional-grade skills for agents, validate them using LLMs, and maintain a lean context window. — agent-skill manifest checks, trigger planning and context budget.', 'extra_ops': [], 'license_verified': False, 'license_detail': 'no licence metadata and no LICENSE file', 'link_status': 'unknown', 'user_num': 9, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/mgechev/skills-best-practices', 'stars': 2336, 'language': 'Python', 'size_kb': 13, 'default_branch': 'main', 'pushed_at': '2026-07-27T16:27:51Z', 'archived': False, 'w2': True, 'num': 10360}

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


def is_mgechev_skills_best_practices_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mgechev_skills_best_practices_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mgechev_skills_best_practices_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mgechev_skills_best_practices_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mgechev_skills_best_practices_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_mgechev_skills_best_practices_available", "mgechev_skills_best_practices_get_info",
    "mgechev_skills_best_practices_memory_add", "mgechev_skills_best_practices_memory_search", "mgechev_skills_best_practices_run",
]
