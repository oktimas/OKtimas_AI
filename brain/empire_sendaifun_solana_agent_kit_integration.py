"""Solana Agent Kit integration for OKTIMAS (1351/550) — agent-economy.

Upstream : https://github.com/sendaifun/solana-agent-kit
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | onchain_agent_plan | agent_spend_limit | agent_wallet_policy | payment_rail_plan

What OKTIMAS does with it: Toolkit of Solana actions (swap, lend, mint) for autonomous agents.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1351, 'slug': 'sendaifun/solana-agent-kit', 'name': 'Solana Agent Kit', 'license': 'Apache-2.0', 'domain': 'agent-economy', 'summary': 'Toolkit of Solana actions (swap, lend, mint) for autonomous agents.', 'extra_ops': ['onchain_agent_plan', 'agent_spend_limit'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_sendaifun_solana_agent_kit_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def sendaifun_solana_agent_kit_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def sendaifun_solana_agent_kit_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def sendaifun_solana_agent_kit_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def sendaifun_solana_agent_kit_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_sendaifun_solana_agent_kit_available",
    "sendaifun_solana_agent_kit_get_info",
    "sendaifun_solana_agent_kit_memory_add",
    "sendaifun_solana_agent_kit_memory_search",
    "sendaifun_solana_agent_kit_run",
]
