"""Multi Agent Travel Planner integration for OKTIMAS (11437/550) — agent-society.

Upstream : https://github.com/bcefghj/multi-agent-travel-planner
License  : unverified
Tier     : native-offline
Ops      : demo | plan | score | vote | episode_stats

What OKTIMAS does with it: 多Agent智能旅游行程规划系统 | Python+Java+Go三语言实现 | 面试全套资料 | 八股文+STAR法则+面试QA.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 11437, 'slug': 'bcefghj/multi-agent-travel-planner', 'name': 'Multi Agent Travel Planner', 'license': 'unverified', 'domain': 'agent-society', 'summary': '多Agent智能旅游行程规划系统 | Python+Java+Go三语言实现 | 面试全套资料 | 八股文+STAR法则+面试QA.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_bcefghj_multi_agent_travel_planner_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def bcefghj_multi_agent_travel_planner_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def bcefghj_multi_agent_travel_planner_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def bcefghj_multi_agent_travel_planner_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def bcefghj_multi_agent_travel_planner_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_bcefghj_multi_agent_travel_planner_available",
    "bcefghj_multi_agent_travel_planner_get_info",
    "bcefghj_multi_agent_travel_planner_memory_add",
    "bcefghj_multi_agent_travel_planner_memory_search",
    "bcefghj_multi_agent_travel_planner_run",
]
