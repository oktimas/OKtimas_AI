"""EvoMaster integration for OKTIMAS (5793/550) — agent-society.

Upstream : https://github.com/sjtu-sai-agents/EvoMaster
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | plan | score | vote | episode_stats

What OKTIMAS does with it: EvoMaster: A Foundational Evolving Agent Framework for Agentic Science at Scale.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5793, 'slug': 'sjtu-sai-agents/EvoMaster', 'name': 'EvoMaster', 'license': 'Apache-2.0', 'domain': 'agent-society', 'summary': 'EvoMaster: A Foundational Evolving Agent Framework for Agentic Science at Scale.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_sjtu_sai_agents_evomaster_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def sjtu_sai_agents_evomaster_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def sjtu_sai_agents_evomaster_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def sjtu_sai_agents_evomaster_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def sjtu_sai_agents_evomaster_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_sjtu_sai_agents_evomaster_available",
    "sjtu_sai_agents_evomaster_get_info",
    "sjtu_sai_agents_evomaster_memory_add",
    "sjtu_sai_agents_evomaster_memory_search",
    "sjtu_sai_agents_evomaster_run",
]
