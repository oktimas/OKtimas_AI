"""dapp-tools integration for OKTIMAS (5054/550) — fintech.

Upstream : https://github.com/dapphub/dapp-tools
License  : unverified
Tier     : native-offline
Ops      : demo | ledger_plan | payment_check | settlement_budget

What OKTIMAS does with it: Dapp-tools (dapphub) — money-flow integration plans, ledger/payment checks and settlement budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5054, 'slug': 'dapphub/dapp-tools', 'name': 'dapp-tools', 'license': 'unverified', 'domain': 'fintech', 'summary': 'Dapp-tools (dapphub) — money-flow integration plans, ledger/payment checks and settlement budgets.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_dapphub_dapp_tools_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def dapphub_dapp_tools_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def dapphub_dapp_tools_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def dapphub_dapp_tools_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def dapphub_dapp_tools_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_dapphub_dapp_tools_available",
    "dapphub_dapp_tools_get_info",
    "dapphub_dapp_tools_memory_add",
    "dapphub_dapp_tools_memory_search",
    "dapphub_dapp_tools_run",
]
