"""Mackerel Agent integration for OKTIMAS (3661/550) — agent-architecture.

Upstream : https://github.com/mackerelio/mackerel-agent
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: mackerel-agent is an agent program to post your hosts' metrics to mackerel.io.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3661, 'slug': 'mackerelio/mackerel-agent', 'name': 'Mackerel Agent', 'license': 'Apache-2.0', 'domain': 'agent-architecture', 'summary': "mackerel-agent is an agent program to post your hosts' metrics to mackerel.io.", 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_mackerelio_mackerel_agent_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mackerelio_mackerel_agent_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mackerelio_mackerel_agent_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mackerelio_mackerel_agent_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mackerelio_mackerel_agent_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mackerelio_mackerel_agent_available",
    "mackerelio_mackerel_agent_get_info",
    "mackerelio_mackerel_agent_memory_add",
    "mackerelio_mackerel_agent_memory_search",
    "mackerelio_mackerel_agent_run",
]
