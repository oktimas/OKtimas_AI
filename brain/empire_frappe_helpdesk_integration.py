"""helpdesk integration for OKTIMAS (6264/550) — erp-suite.

Upstream : https://github.com/frappe/helpdesk
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | module_map | erp_ledger_plan | stock_plan | payroll_plan

What OKTIMAS does with it: helpdesk (frappe) — module map, ledger plan, stock plan and payroll/HR budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6264, 'slug': 'frappe/helpdesk', 'name': 'helpdesk', 'license': 'AGPL-3.0', 'domain': 'erp-suite', 'summary': 'helpdesk (frappe) — module map, ledger plan, stock plan and payroll/HR budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE)'}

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


def is_frappe_helpdesk_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def frappe_helpdesk_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def frappe_helpdesk_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def frappe_helpdesk_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def frappe_helpdesk_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_frappe_helpdesk_available",
    "frappe_helpdesk_get_info",
    "frappe_helpdesk_memory_add",
    "frappe_helpdesk_memory_search",
    "frappe_helpdesk_run",
]
