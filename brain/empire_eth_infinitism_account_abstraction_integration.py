"""ERC-4337 Account Abstraction integration for OKTIMAS (1337/550) — chain-client.

Upstream : https://github.com/eth-infinitism/account-abstraction
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | wallet_plan | chain_tx_plan | abi_call_plan | chain_risk_check

What OKTIMAS does with it: Account abstraction via UserOperations, bundlers and paymasters.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1337, 'slug': 'eth-infinitism/account-abstraction', 'name': 'ERC-4337 Account Abstraction', 'license': 'GPL-3.0', 'domain': 'chain-client', 'summary': 'Account abstraction via UserOperations, bundlers and paymasters.', 'extra_ops': ['wallet_plan', 'chain_tx_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_eth_infinitism_account_abstraction_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def eth_infinitism_account_abstraction_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def eth_infinitism_account_abstraction_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def eth_infinitism_account_abstraction_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def eth_infinitism_account_abstraction_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_eth_infinitism_account_abstraction_available",
    "eth_infinitism_account_abstraction_get_info",
    "eth_infinitism_account_abstraction_memory_add",
    "eth_infinitism_account_abstraction_memory_search",
    "eth_infinitism_account_abstraction_run",
]
