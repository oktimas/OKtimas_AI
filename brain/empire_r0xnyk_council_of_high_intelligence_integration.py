"""Council of High Intelligence integration for OKTIMAS (2726/550) — multi-agent.

Upstream : https://github.com/0xNyk/council-of-high-intelligence
License  : MIT
Tier     : native-offline
Ops      : demo | debate | role_plan | debate_round | consensus_check | turn_budget

What OKTIMAS does with it: Structured multi-perspective deliberation: run full councils, focused triads or duo debates across coding agents.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2726, 'slug': '0xNyk/council-of-high-intelligence', 'name': 'Council of High Intelligence', 'license': 'MIT', 'domain': 'multi-agent', 'summary': 'Structured multi-perspective deliberation: run full councils, focused triads or duo debates across coding agents.', 'extra_ops': ['debate'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_r0xnyk_council_of_high_intelligence_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def r0xnyk_council_of_high_intelligence_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def r0xnyk_council_of_high_intelligence_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def r0xnyk_council_of_high_intelligence_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def r0xnyk_council_of_high_intelligence_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_r0xnyk_council_of_high_intelligence_available",
    "r0xnyk_council_of_high_intelligence_get_info",
    "r0xnyk_council_of_high_intelligence_memory_add",
    "r0xnyk_council_of_high_intelligence_memory_search",
    "r0xnyk_council_of_high_intelligence_run",
]
