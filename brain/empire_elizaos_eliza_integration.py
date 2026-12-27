"""Eliza integration for OKTIMAS (1349/550) — agent-economy.

Upstream : https://github.com/elizaOS/eliza
License  : MIT
Tier     : native-offline
Ops      : demo | onchain_agent_plan | agent_wallet_policy | payment_rail_plan | agent_spend_limit

What OKTIMAS does with it: Agent framework for social and on-chain characters with plugins and memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1349, 'slug': 'elizaOS/eliza', 'name': 'Eliza', 'license': 'MIT', 'domain': 'agent-economy', 'summary': 'Agent framework for social and on-chain characters with plugins and memory.', 'extra_ops': ['onchain_agent_plan', 'agent_wallet_policy'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_elizaos_eliza_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def elizaos_eliza_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def elizaos_eliza_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def elizaos_eliza_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def elizaos_eliza_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_elizaos_eliza_available",
    "elizaos_eliza_get_info",
    "elizaos_eliza_memory_add",
    "elizaos_eliza_memory_search",
    "elizaos_eliza_run",
]
