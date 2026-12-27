"""Awesome Nuwa integration for OKTIMAS (12127/550) — prompt-optimization.

Upstream : https://github.com/nuwa-skills/awesome-nuwa
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Awesome list of 女娲.skill — 用女娲蒸馏的人物思维框架合集 | Distilled human thinking frameworks for Agent Skills.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 12127, 'slug': 'nuwa-skills/awesome-nuwa', 'name': 'Awesome Nuwa', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'Awesome list of 女娲.skill — 用女娲蒸馏的人物思维框架合集 | Distilled human thinking frameworks for Agent Skills.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_nuwa_skills_awesome_nuwa_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def nuwa_skills_awesome_nuwa_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def nuwa_skills_awesome_nuwa_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def nuwa_skills_awesome_nuwa_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def nuwa_skills_awesome_nuwa_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_nuwa_skills_awesome_nuwa_available",
    "nuwa_skills_awesome_nuwa_get_info",
    "nuwa_skills_awesome_nuwa_memory_add",
    "nuwa_skills_awesome_nuwa_memory_search",
    "nuwa_skills_awesome_nuwa_run",
]
