"""Merlin Agent integration for OKTIMAS (4550/550) — agent-architecture.

Upstream : https://github.com/Ne0nd0g/merlin-agent
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Post-exploitation agent for Merlin.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4550, 'slug': 'Ne0nd0g/merlin-agent', 'name': 'Merlin Agent', 'license': 'GPL-3.0', 'domain': 'agent-architecture', 'summary': 'Post-exploitation agent for Merlin.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU General Public License v3.0'}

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


def is_ne0nd0g_merlin_agent_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ne0nd0g_merlin_agent_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ne0nd0g_merlin_agent_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ne0nd0g_merlin_agent_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ne0nd0g_merlin_agent_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ne0nd0g_merlin_agent_available",
    "ne0nd0g_merlin_agent_get_info",
    "ne0nd0g_merlin_agent_memory_add",
    "ne0nd0g_merlin_agent_memory_search",
    "ne0nd0g_merlin_agent_run",
]
