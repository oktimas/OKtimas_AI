"""AI Era Job Kit integration for OKTIMAS (6648/550) — prompt-optimization.

Upstream : https://github.com/Vets-Who-Code/ai-era-job-kit
License  : unverified
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: A free, portfolio-first job search kit for software engineers in the AI era. It scores your resume, LinkedIn, GitHub and portfolio against live O*NET and BLS data, then rebuilds them. 7 skills, 7 agents, 3 commands, no API keys. Built by…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6648, 'slug': 'Vets-Who-Code/ai-era-job-kit', 'name': 'AI Era Job Kit', 'license': 'unverified', 'domain': 'prompt-optimization', 'summary': 'A free, portfolio-first job search kit for software engineers in the AI era. It scores your resume, LinkedIn, GitHub and portfolio against live O*NET and BLS data, then rebuilds them. 7 skills, 7 agents, 3 commands, no API keys. Built by…', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_vets_who_code_ai_era_job_kit_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def vets_who_code_ai_era_job_kit_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def vets_who_code_ai_era_job_kit_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def vets_who_code_ai_era_job_kit_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def vets_who_code_ai_era_job_kit_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_vets_who_code_ai_era_job_kit_available",
    "vets_who_code_ai_era_job_kit_get_info",
    "vets_who_code_ai_era_job_kit_memory_add",
    "vets_who_code_ai_era_job_kit_memory_search",
    "vets_who_code_ai_era_job_kit_run",
]
