"""ROMA integration for OKTIMAS (2699/550) — multi-agent.

Upstream : https://github.com/sentient-agi/ROMA
License  : unverified
Tier     : native-offline
Ops      : demo | agent_spec | role_plan | debate_round | consensus_check | turn_budget

What OKTIMAS does with it: Recursive-Open-Meta-Agent: a meta-agent framework to build high-performance multi-agent systems.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2699, 'slug': 'sentient-agi/ROMA', 'name': 'ROMA', 'license': 'unverified', 'domain': 'multi-agent', 'summary': 'Recursive-Open-Meta-Agent: a meta-agent framework to build high-performance multi-agent systems.', 'extra_ops': ['agent_spec'], 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_sentient_agi_roma_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def sentient_agi_roma_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def sentient_agi_roma_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def sentient_agi_roma_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def sentient_agi_roma_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_sentient_agi_roma_available",
    "sentient_agi_roma_get_info",
    "sentient_agi_roma_memory_add",
    "sentient_agi_roma_memory_search",
    "sentient_agi_roma_run",
]
