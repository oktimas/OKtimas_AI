"""ReSearch integration for OKTIMAS (99/550) — post-training-rl.

Upstream : https://github.com/Agent-RL/ReSearch
License  : MIT
Tier     : native-offline
Ops      : demo | search_loop | rl_recipe | compress | config_review | train_plan | loss | dataset_audit

What OKTIMAS does with it: ReSearch (Agent-RL) — post-training-rl integration: OKTIMAS-native ops over the paper/API contract, with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 99, 'slug': 'Agent-RL/ReSearch', 'name': 'ReSearch', 'license': 'MIT', 'domain': 'post-training-rl', 'summary': 'ReSearch (Agent-RL) — post-training-rl integration: OKTIMAS-native ops over the paper/API contract, with memory.', 'extra_ops': ['search_loop', 'rl_recipe', 'compress'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_agent_rl_research_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def agent_rl_research_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def agent_rl_research_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def agent_rl_research_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def agent_rl_research_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_agent_rl_research_available",
    "agent_rl_research_get_info",
    "agent_rl_research_memory_add",
    "agent_rl_research_memory_search",
    "agent_rl_research_run",
]
