"""maybe integration for OKTIMAS (6040/550) — accounting.

Upstream : https://github.com/maybe-finance/maybe
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | ledger_balance | invoice_plan | billing_meter | reconciliation

What OKTIMAS does with it: Maybe (maybe-finance) — ledger/invoice plans, reconciliation checks and tax budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6040, 'slug': 'maybe-finance/maybe', 'name': 'maybe', 'license': 'AGPL-3.0', 'domain': 'accounting', 'summary': 'Maybe (maybe-finance) — ledger/invoice plans, reconciliation checks and tax budgets.', 'link_status': 'archived', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE)'}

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


def is_maybe_finance_maybe_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def maybe_finance_maybe_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def maybe_finance_maybe_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def maybe_finance_maybe_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def maybe_finance_maybe_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_maybe_finance_maybe_available",
    "maybe_finance_maybe_get_info",
    "maybe_finance_maybe_memory_add",
    "maybe_finance_maybe_memory_search",
    "maybe_finance_maybe_run",
]
