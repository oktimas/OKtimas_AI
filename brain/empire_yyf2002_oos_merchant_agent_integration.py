"""Merchant Agent integration for OKTIMAS (4761/550) — rag-graph.

Upstream : https://github.com/yyf2002-oos/merchant-agent
License  : unverified
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: AI 驱动的电商全流程自动化系统。选品、上架、客服、运营分析、货源筛选，基于 DeepSeek V4 + Ollama 混合模型路由，自驱型 ReAct Agent 框架.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4761, 'slug': 'yyf2002-oos/merchant-agent', 'name': 'Merchant Agent', 'license': 'unverified', 'domain': 'rag-graph', 'summary': 'AI 驱动的电商全流程自动化系统。选品、上架、客服、运营分析、货源筛选，基于 DeepSeek V4 + Ollama 混合模型路由，自驱型 ReAct Agent 框架.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_yyf2002_oos_merchant_agent_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def yyf2002_oos_merchant_agent_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def yyf2002_oos_merchant_agent_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def yyf2002_oos_merchant_agent_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def yyf2002_oos_merchant_agent_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_yyf2002_oos_merchant_agent_available",
    "yyf2002_oos_merchant_agent_get_info",
    "yyf2002_oos_merchant_agent_memory_add",
    "yyf2002_oos_merchant_agent_memory_search",
    "yyf2002_oos_merchant_agent_run",
]
