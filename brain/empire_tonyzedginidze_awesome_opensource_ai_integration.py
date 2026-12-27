"""Awesome Open-Source AI integration for OKTIMAS (2710/550) — learning-corpus.

Upstream : https://github.com/tonyzedginidze/awesome-opensource-ai
License  : CC0-1.0
Tier     : native-offline
Ops      : demo | study_plan | curriculum_map | corpus_audit | exercise_plan

What OKTIMAS does with it: Curated list of the best truly open-source AI projects, models, tools and infrastructure.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2710, 'slug': 'tonyzedginidze/awesome-opensource-ai', 'name': 'Awesome Open-Source AI', 'license': 'CC0-1.0', 'domain': 'learning-corpus', 'summary': 'Curated list of the best truly open-source AI projects, models, tools and infrastructure.', 'extra_ops': ['study_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Creative Commons Zero v1.0 Universal'}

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


def is_tonyzedginidze_awesome_opensource_ai_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tonyzedginidze_awesome_opensource_ai_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tonyzedginidze_awesome_opensource_ai_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tonyzedginidze_awesome_opensource_ai_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tonyzedginidze_awesome_opensource_ai_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_tonyzedginidze_awesome_opensource_ai_available",
    "tonyzedginidze_awesome_opensource_ai_get_info",
    "tonyzedginidze_awesome_opensource_ai_memory_add",
    "tonyzedginidze_awesome_opensource_ai_memory_search",
    "tonyzedginidze_awesome_opensource_ai_run",
]
