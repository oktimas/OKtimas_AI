"""Safe Smart Account integration for OKTIMAS (1336/550) — chain-client.

Upstream : https://github.com/safe-global/safe-smart-account
License  : LGPL-3.0
Tier     : native-offline
Ops      : demo | wallet_plan | abi_call_plan | chain_tx_plan | chain_risk_check

What OKTIMAS does with it: Multisig smart account with modules, guards and thresholds.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1336, 'slug': 'safe-global/safe-smart-account', 'name': 'Safe Smart Account', 'license': 'LGPL-3.0', 'domain': 'chain-client', 'summary': 'Multisig smart account with modules, guards and thresholds.', 'extra_ops': ['wallet_plan', 'abi_call_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'LGPL-3.0 (read from LICENSE)'}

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


def is_safe_global_safe_smart_account_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def safe_global_safe_smart_account_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def safe_global_safe_smart_account_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def safe_global_safe_smart_account_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def safe_global_safe_smart_account_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_safe_global_safe_smart_account_available",
    "safe_global_safe_smart_account_get_info",
    "safe_global_safe_smart_account_memory_add",
    "safe_global_safe_smart_account_memory_search",
    "safe_global_safe_smart_account_run",
]
