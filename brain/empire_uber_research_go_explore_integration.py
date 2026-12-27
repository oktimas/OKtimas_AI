"""go-explore integration for OKTIMAS (407/550) — knowledge-edit.

Upstream : https://github.com/uber-research/go-explore
License  : unverified
Tier     : native-offline
Ops      : demo | episode_stats | qd | edit_plan | score | config_review

What OKTIMAS does with it: go-explore (uber-research) — knowledge-edit integration: OKTIMAS-native ops over the paper/API contract, with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 407, 'slug': 'uber-research/go-explore', 'name': 'go-explore', 'license': 'unverified', 'domain': 'knowledge-edit', 'summary': 'go-explore (uber-research) — knowledge-edit integration: OKTIMAS-native ops over the paper/API contract, with memory.', 'extra_ops': ['episode_stats', 'qd'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_uber_research_go_explore_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def uber_research_go_explore_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def uber_research_go_explore_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def uber_research_go_explore_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def uber_research_go_explore_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_uber_research_go_explore_available",
    "uber_research_go_explore_get_info",
    "uber_research_go_explore_memory_add",
    "uber_research_go_explore_memory_search",
    "uber_research_go_explore_run",
]
