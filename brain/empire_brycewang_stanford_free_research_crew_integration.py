"""Free Research Crew integration for OKTIMAS (9714/550) — prompt-optimization.

Upstream : https://github.com/brycewang-stanford/Free-Research-Crew
License  : CC0-1.0
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Free-Research-Crew (免费助研团): a crew of RA agents that works under you as PI on CS & social-science papers, running real experiments and data models, built on a curated hub of 6,000+ research skills. | 多智能体助研团队：你做 PI，助研团跑真实验、真数据，协作完成计算机与社科论文。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9714, 'slug': 'brycewang-stanford/Free-Research-Crew', 'name': 'Free Research Crew', 'license': 'CC0-1.0', 'domain': 'prompt-optimization', 'summary': 'Free-Research-Crew (免费助研团): a crew of RA agents that works under you as PI on CS & social-science papers, running real experiments and data models, built on a curated hub of 6,000+ research skills. | 多智能体助研团队：你做 PI，助研团跑真实验、真数据，协作完成计算机与社科论文。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Creative Commons Zero v1.0 Universal'}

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


def is_brycewang_stanford_free_research_crew_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def brycewang_stanford_free_research_crew_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def brycewang_stanford_free_research_crew_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def brycewang_stanford_free_research_crew_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def brycewang_stanford_free_research_crew_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_brycewang_stanford_free_research_crew_available",
    "brycewang_stanford_free_research_crew_get_info",
    "brycewang_stanford_free_research_crew_memory_add",
    "brycewang_stanford_free_research_crew_memory_search",
    "brycewang_stanford_free_research_crew_run",
]
