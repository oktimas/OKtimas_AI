"""Dwolla/demo-dwolla integration for OKTIMAS (7007/550) — payments-ledger.

Upstream : https://github.com/Dwolla/dwolla-v2-node
License  : MIT
Tier     : native-offline
Ops      : demo | ledger_post_plan | double_entry_check | settlement_plan | ach_validate | iso20022_plan

What OKTIMAS does with it: Demo Dwolla (Dwolla) — payment flow plans, ledger/idempotency checks and fee budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7007, 'slug': 'Dwolla/dwolla-v2-node', 'name': 'Dwolla/demo-dwolla', 'license': 'MIT', 'domain': 'payments-ledger', 'summary': 'Demo Dwolla (Dwolla) — payment flow plans, ledger/idempotency checks and fee budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE.txt)'}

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


def is_dwolla_dwolla_v2_node_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def dwolla_dwolla_v2_node_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def dwolla_dwolla_v2_node_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def dwolla_dwolla_v2_node_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def dwolla_dwolla_v2_node_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_dwolla_dwolla_v2_node_available",
    "dwolla_dwolla_v2_node_get_info",
    "dwolla_dwolla_v2_node_memory_add",
    "dwolla_dwolla_v2_node_memory_search",
    "dwolla_dwolla_v2_node_run",
]
