"""Unit Node Sdk integration for OKTIMAS (7466/550) — payments-ledger.

Upstream : https://github.com/unit-finance/unit-node-sdk
License  : MPL-2.0
Tier     : native-offline
Ops      : demo | ledger_post_plan | double_entry_check | settlement_plan | ach_validate | iso20022_plan

What OKTIMAS does with it: Unit Node Sdk (unit-finance) — ledger/payment plans with double-entry and settlement checks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7466, 'slug': 'unit-finance/unit-node-sdk', 'name': 'Unit Node Sdk', 'license': 'MPL-2.0', 'domain': 'payments-ledger', 'summary': 'Unit Node Sdk (unit-finance) — ledger/payment plans with double-entry and settlement checks.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MPL-2.0 (read from LICENSE)'}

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


def is_unit_finance_unit_node_sdk_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def unit_finance_unit_node_sdk_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def unit_finance_unit_node_sdk_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def unit_finance_unit_node_sdk_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def unit_finance_unit_node_sdk_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_unit_finance_unit_node_sdk_available",
    "unit_finance_unit_node_sdk_get_info",
    "unit_finance_unit_node_sdk_memory_add",
    "unit_finance_unit_node_sdk_memory_search",
    "unit_finance_unit_node_sdk_run",
]
