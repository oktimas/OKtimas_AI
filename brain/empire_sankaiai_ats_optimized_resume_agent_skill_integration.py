"""Ats Optimized Resume Agent Skill integration for OKTIMAS (5003/550) — prompt-optimization.

Upstream : https://github.com/SankaiAI/ats-optimized-resume-agent-skill
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: This is an agent skill for coding agents like Claude code to use to tailor your resume, avoiding AI-generated wordings and automatically generate a concise and completely well-formatted resume in Docx for you.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5003, 'slug': 'SankaiAI/ats-optimized-resume-agent-skill', 'name': 'Ats Optimized Resume Agent Skill', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'This is an agent skill for coding agents like Claude code to use to tailor your resume, avoiding AI-generated wordings and automatically generate a concise and completely well-formatted resume in Docx for you.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_sankaiai_ats_optimized_resume_agent_skill_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def sankaiai_ats_optimized_resume_agent_skill_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def sankaiai_ats_optimized_resume_agent_skill_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def sankaiai_ats_optimized_resume_agent_skill_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def sankaiai_ats_optimized_resume_agent_skill_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_sankaiai_ats_optimized_resume_agent_skill_available",
    "sankaiai_ats_optimized_resume_agent_skill_get_info",
    "sankaiai_ats_optimized_resume_agent_skill_memory_add",
    "sankaiai_ats_optimized_resume_agent_skill_memory_search",
    "sankaiai_ats_optimized_resume_agent_skill_run",
]
