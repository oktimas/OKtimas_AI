"""pendle-core-v2-public integration for OKTIMAS (4514/550) — blockchain-defi.

Upstream : https://github.com/pendle-finance/pendle-core-v2-public
License  : unverified
Tier     : native-offline
Ops      : demo | chain_contract_plan | abi_check | gas_budget

What OKTIMAS does with it: pendle-core-v2-public (pendle-finance) — contract/deployment plans, ABI/invariant checks and gas budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4514, 'slug': 'pendle-finance/pendle-core-v2-public', 'name': 'pendle-core-v2-public', 'license': 'unverified', 'domain': 'blockchain-defi', 'summary': 'pendle-core-v2-public (pendle-finance) — contract/deployment plans, ABI/invariant checks and gas budgets.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_pendle_finance_pendle_core_v2_public_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pendle_finance_pendle_core_v2_public_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pendle_finance_pendle_core_v2_public_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pendle_finance_pendle_core_v2_public_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pendle_finance_pendle_core_v2_public_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_pendle_finance_pendle_core_v2_public_available",
    "pendle_finance_pendle_core_v2_public_get_info",
    "pendle_finance_pendle_core_v2_public_memory_add",
    "pendle_finance_pendle_core_v2_public_memory_search",
    "pendle_finance_pendle_core_v2_public_run",
]
