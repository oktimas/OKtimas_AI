"""Spellcaster integration for OKTIMAS (5540/550) — agent-architecture.

Upstream : https://github.com/AgentOps-AI/Spellcaster
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: AI agent to automatically check grammar and spelling on documentation files.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5540, 'slug': 'AgentOps-AI/Spellcaster', 'name': 'Spellcaster', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'AI agent to automatically check grammar and spelling on documentation files.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_agentops_ai_spellcaster_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def agentops_ai_spellcaster_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def agentops_ai_spellcaster_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def agentops_ai_spellcaster_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def agentops_ai_spellcaster_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_agentops_ai_spellcaster_available",
    "agentops_ai_spellcaster_get_info",
    "agentops_ai_spellcaster_memory_add",
    "agentops_ai_spellcaster_memory_search",
    "agentops_ai_spellcaster_run",
]
