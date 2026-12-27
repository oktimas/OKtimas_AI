"""Company Research Agent integration for OKTIMAS (12 · guy-hartstein/company-research-agent) — web-search.

Upstream : https://github.com/guy-hartstein/company-research-agent
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | search_plan | result_normalize | answer_citations

What OKTIMAS does with it: An agentic company research tool powered by LangGraph and Tavily that conducts deep diligence on companies using a multi-agent framework. It leverages OpenRouter on the backend for rapid… — search plans, result normalisation and citation checks.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'guy-hartstein/company-research-agent', 'name': 'Company Research Agent', 'license': 'Apache-2.0', 'domain': 'web-search', 'summary': 'An agentic company research tool powered by LangGraph and Tavily that conducts deep diligence on companies using a multi-agent framework. It leverages OpenRouter on the backend for rapid… — search plans, result normalisation and citation checks.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache License 2.0', 'link_status': 'ok', 'user_num': 12, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/guy-hartstein/company-research-agent', 'stars': 2332, 'language': 'Python', 'size_kb': 34570, 'default_branch': 'main', 'pushed_at': '2026-12-16T23:22:24Z', 'archived': False, 'w2': True, 'num': 10363}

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


def is_guy_hartstein_company_research_agent_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def guy_hartstein_company_research_agent_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def guy_hartstein_company_research_agent_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def guy_hartstein_company_research_agent_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def guy_hartstein_company_research_agent_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_guy_hartstein_company_research_agent_available", "guy_hartstein_company_research_agent_get_info",
    "guy_hartstein_company_research_agent_memory_add", "guy_hartstein_company_research_agent_memory_search", "guy_hartstein_company_research_agent_run",
]
