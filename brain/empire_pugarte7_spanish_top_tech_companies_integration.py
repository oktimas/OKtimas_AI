"""Spanish Top Tech Companies integration for OKTIMAS (3918/550) — agent-architecture.

Upstream : https://github.com/pugarte7/spanish-top-tech-companies
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: MCP server to find and apply to tech jobs in Spain with your AI agent: job search, remote jobs, companies, salaries, auto apply. MCP para buscar trabajo y empleo tech en España: ofertas en remoto, empresas tecnológicas, sueldos y salarios…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3918, 'slug': 'pugarte7/spanish-top-tech-companies', 'name': 'Spanish Top Tech Companies', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'MCP server to find and apply to tech jobs in Spain with your AI agent: job search, remote jobs, companies, salaries, auto apply. MCP para buscar trabajo y empleo tech en España: ofertas en remoto, empresas tecnológicas, sueldos y salarios…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_pugarte7_spanish_top_tech_companies_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pugarte7_spanish_top_tech_companies_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pugarte7_spanish_top_tech_companies_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pugarte7_spanish_top_tech_companies_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pugarte7_spanish_top_tech_companies_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_pugarte7_spanish_top_tech_companies_available",
    "pugarte7_spanish_top_tech_companies_get_info",
    "pugarte7_spanish_top_tech_companies_memory_add",
    "pugarte7_spanish_top_tech_companies_memory_search",
    "pugarte7_spanish_top_tech_companies_run",
]
