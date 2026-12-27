"""Data Analysis Agent integration for OKTIMAS (5862/550) — agent-architecture.

Upstream : https://github.com/li-xiu-qi/data_analysis_agent
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 数据分析智能体 (Data Analysis Agent)：基于LLM的智能数据分析智能体.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5862, 'slug': 'li-xiu-qi/data_analysis_agent', 'name': 'Data Analysis Agent', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': '数据分析智能体 (Data Analysis Agent)：基于LLM的智能数据分析智能体.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_li_xiu_qi_data_analysis_agent_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def li_xiu_qi_data_analysis_agent_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def li_xiu_qi_data_analysis_agent_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def li_xiu_qi_data_analysis_agent_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def li_xiu_qi_data_analysis_agent_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_li_xiu_qi_data_analysis_agent_available",
    "li_xiu_qi_data_analysis_agent_get_info",
    "li_xiu_qi_data_analysis_agent_memory_add",
    "li_xiu_qi_data_analysis_agent_memory_search",
    "li_xiu_qi_data_analysis_agent_run",
]
