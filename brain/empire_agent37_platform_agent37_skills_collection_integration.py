"""Agent37 Skills Collection integration for OKTIMAS (6127/550) — prompt-optimization.

Upstream : https://github.com/agent37-platform/agent37-skills-collection
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Collection of useful Claude AI skills and commands.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6127, 'slug': 'agent37-platform/agent37-skills-collection', 'name': 'Agent37 Skills Collection', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'Collection of useful Claude AI skills and commands.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_agent37_platform_agent37_skills_collection_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def agent37_platform_agent37_skills_collection_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def agent37_platform_agent37_skills_collection_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def agent37_platform_agent37_skills_collection_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def agent37_platform_agent37_skills_collection_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_agent37_platform_agent37_skills_collection_available",
    "agent37_platform_agent37_skills_collection_get_info",
    "agent37_platform_agent37_skills_collection_memory_add",
    "agent37_platform_agent37_skills_collection_memory_search",
    "agent37_platform_agent37_skills_collection_run",
]
