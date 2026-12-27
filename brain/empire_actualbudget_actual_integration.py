"""actual integration for OKTIMAS (7734/550) — accounting.

Upstream : https://github.com/actualbudget/actual
License  : MIT
Tier     : native-offline
Ops      : demo | ledger_balance | invoice_plan | billing_meter | reconciliation

What OKTIMAS does with it: Actual (actualbudget) — ledger balancing, invoice plans, billing meters and reconciliation checks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7734, 'slug': 'actualbudget/actual', 'name': 'actual', 'license': 'MIT', 'domain': 'accounting', 'summary': 'Actual (actualbudget) — ledger balancing, invoice plans, billing meters and reconciliation checks.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (clone from LICENSE.txt)'}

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


def is_actualbudget_actual_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def actualbudget_actual_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def actualbudget_actual_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def actualbudget_actual_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def actualbudget_actual_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_actualbudget_actual_available",
    "actualbudget_actual_get_info",
    "actualbudget_actual_memory_add",
    "actualbudget_actual_memory_search",
    "actualbudget_actual_run",
]
