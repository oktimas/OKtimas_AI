"""dolibarr integration for OKTIMAS (6267/550) — erp-suite.

Upstream : https://github.com/Dolibarr/dolibarr
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | module_map | erp_ledger_plan | stock_plan | payroll_plan

What OKTIMAS does with it: dolibarr (Dolibarr) — module map, ledger plan, stock plan and payroll/HR budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6267, 'slug': 'Dolibarr/dolibarr', 'name': 'dolibarr', 'license': 'GPL-3.0', 'domain': 'erp-suite', 'summary': 'dolibarr (Dolibarr) — module map, ledger plan, stock plan and payroll/HR budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from COPYING)'}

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


def is_dolibarr_dolibarr_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def dolibarr_dolibarr_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def dolibarr_dolibarr_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def dolibarr_dolibarr_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def dolibarr_dolibarr_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_dolibarr_dolibarr_available",
    "dolibarr_dolibarr_get_info",
    "dolibarr_dolibarr_memory_add",
    "dolibarr_dolibarr_memory_search",
    "dolibarr_dolibarr_run",
]
