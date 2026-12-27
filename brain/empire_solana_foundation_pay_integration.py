"""Pay integration for OKTIMAS (402 · solana-foundation/pay) — agent-economy.

Upstream : https://github.com/solana-foundation/pay
License  : MIT
Tier     : native-offline
Ops      : demo | agent_wallet_policy | onchain_agent_plan | payment_rail_plan | agent_spend_limit

What OKTIMAS does with it: Building blocks (CLI + MCP) for Agentic payments (x402, MPP). — agent wallet policies, payment rails and spend limits.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'solana-foundation/pay', 'name': 'Pay', 'license': 'MIT', 'domain': 'agent-economy', 'summary': 'Building blocks (CLI + MCP) for Agentic payments (x402, MPP). — agent wallet policies, payment rails and spend limits.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 402, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/solana-foundation/pay', 'stars': 1815, 'language': 'Rust', 'size_kb': 21210, 'default_branch': 'main', 'pushed_at': '2026-12-18T23:39:30Z', 'archived': False, 'w2': True, 'num': 10725}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_solana_foundation_pay_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def solana_foundation_pay_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def solana_foundation_pay_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def solana_foundation_pay_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def solana_foundation_pay_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_solana_foundation_pay_available", "solana_foundation_pay_get_info",
    "solana_foundation_pay_memory_add", "solana_foundation_pay_memory_search", "solana_foundation_pay_run",
]
