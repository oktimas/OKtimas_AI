"""Paper2Agent integration for OKTIMAS (2883/550) — agent-architecture.

Upstream : https://github.com/jmiao24/Paper2Agent
License  : MIT
Tier     : native-offline
Ops      : demo | agent_spec | plan | score | vote | reflect | compress

What OKTIMAS does with it: Multi-agent system that transforms research papers into interactive AI agents.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2883, 'slug': 'jmiao24/Paper2Agent', 'name': 'Paper2Agent', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'Multi-agent system that transforms research papers into interactive AI agents.', 'extra_ops': ['agent_spec'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_jmiao24_paper2agent_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jmiao24_paper2agent_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jmiao24_paper2agent_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jmiao24_paper2agent_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jmiao24_paper2agent_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jmiao24_paper2agent_available",
    "jmiao24_paper2agent_get_info",
    "jmiao24_paper2agent_memory_add",
    "jmiao24_paper2agent_memory_search",
    "jmiao24_paper2agent_run",
]
