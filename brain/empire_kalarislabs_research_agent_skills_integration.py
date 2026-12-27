"""Research Agent Skills integration for OKTIMAS (9666/550) — rl-environment.

Upstream : https://github.com/KalarisLabs/research-agent-skills
License  : MIT
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: Turn your AI agents into academic researchers and co-scientists with over 250 skills solving the biggest problems in agent assisted research.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9666, 'slug': 'KalarisLabs/research-agent-skills', 'name': 'Research Agent Skills', 'license': 'MIT', 'domain': 'rl-environment', 'summary': 'Turn your AI agents into academic researchers and co-scientists with over 250 skills solving the biggest problems in agent assisted research.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_kalarislabs_research_agent_skills_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def kalarislabs_research_agent_skills_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def kalarislabs_research_agent_skills_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def kalarislabs_research_agent_skills_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def kalarislabs_research_agent_skills_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_kalarislabs_research_agent_skills_available",
    "kalarislabs_research_agent_skills_get_info",
    "kalarislabs_research_agent_skills_memory_add",
    "kalarislabs_research_agent_skills_memory_search",
    "kalarislabs_research_agent_skills_run",
]
