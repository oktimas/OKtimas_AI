"""Yichen Skills integration for OKTIMAS (2671/550) — agent-skills.

Upstream : https://github.com/mcncarl/yichen-skills
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | skill_plan | skill_manifest_check | skill_token_budget | skill_matrix

What OKTIMAS does with it: 14 skills and a Codex plugin for research, WeChat articles, local data, transcription and more.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2671, 'slug': 'mcncarl/yichen-skills', 'name': 'Yichen Skills', 'license': 'NOASSERTION', 'domain': 'agent-skills', 'summary': '14 skills and a Codex plugin for research, WeChat articles, local data, transcription and more.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_mcncarl_yichen_skills_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mcncarl_yichen_skills_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mcncarl_yichen_skills_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mcncarl_yichen_skills_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mcncarl_yichen_skills_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mcncarl_yichen_skills_available",
    "mcncarl_yichen_skills_get_info",
    "mcncarl_yichen_skills_memory_add",
    "mcncarl_yichen_skills_memory_search",
    "mcncarl_yichen_skills_run",
]
