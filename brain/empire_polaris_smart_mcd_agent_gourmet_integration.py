"""Mcd Agent Gourmet integration for OKTIMAS (7060/550) — prompt-optimization.

Upstream : https://github.com/polaris-smart/mcd-agent-gourmet
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Say "¥35, not spicy, no ice" → one answer + a copyable order card. Official calculate-price only. Zero-dependency MCP skill. 麦当劳点餐 Skill.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7060, 'slug': 'polaris-smart/mcd-agent-gourmet', 'name': 'Mcd Agent Gourmet', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'Say "¥35, not spicy, no ice" → one answer + a copyable order card. Official calculate-price only. Zero-dependency MCP skill. 麦当劳点餐 Skill.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_polaris_smart_mcd_agent_gourmet_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def polaris_smart_mcd_agent_gourmet_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def polaris_smart_mcd_agent_gourmet_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def polaris_smart_mcd_agent_gourmet_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def polaris_smart_mcd_agent_gourmet_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_polaris_smart_mcd_agent_gourmet_available",
    "polaris_smart_mcd_agent_gourmet_get_info",
    "polaris_smart_mcd_agent_gourmet_memory_add",
    "polaris_smart_mcd_agent_gourmet_memory_search",
    "polaris_smart_mcd_agent_gourmet_run",
]
