"""Geo First Principles integration for OKTIMAS (10305/550) — prompt-optimization.

Upstream : https://github.com/ALLENLION35/geo-first-principles
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: GEO第一性原理：面向企业负责人的开源 GEO 经营分析 Agent Skill｜GEO十环体系第0环｜从行业竞争、客户需求与成交逻辑判断值不值得做 GEO、价值在哪与 30 天路线｜星辰汇AI（StarlinkGEO）· allenlion 出品.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10305, 'slug': 'ALLENLION35/geo-first-principles', 'name': 'Geo First Principles', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'GEO第一性原理：面向企业负责人的开源 GEO 经营分析 Agent Skill｜GEO十环体系第0环｜从行业竞争、客户需求与成交逻辑判断值不值得做 GEO、价值在哪与 30 天路线｜星辰汇AI（StarlinkGEO）· allenlion 出品.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_allenlion35_geo_first_principles_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def allenlion35_geo_first_principles_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def allenlion35_geo_first_principles_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def allenlion35_geo_first_principles_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def allenlion35_geo_first_principles_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_allenlion35_geo_first_principles_available",
    "allenlion35_geo_first_principles_get_info",
    "allenlion35_geo_first_principles_memory_add",
    "allenlion35_geo_first_principles_memory_search",
    "allenlion35_geo_first_principles_run",
]
