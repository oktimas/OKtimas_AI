"""horilla integration for OKTIMAS (7773/550) — erp-suite.

Upstream : https://github.com/horilla-opensource/horilla
License  : LGPL-2.1
Tier     : native-offline
Ops      : demo | module_map | erp_ledger_plan | stock_plan | payroll_plan

What OKTIMAS does with it: Horilla (horilla-opensource) — module maps, ERP ledger plans, stock plans and payroll plans.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7773, 'slug': 'horilla-opensource/horilla', 'name': 'horilla', 'license': 'LGPL-2.1', 'domain': 'erp-suite', 'summary': 'Horilla (horilla-opensource) — module maps, ERP ledger plans, stock plans and payroll plans.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'LGPL-2.1 (LICENSE fetched from main)'}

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


def is_horilla_opensource_horilla_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def horilla_opensource_horilla_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def horilla_opensource_horilla_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def horilla_opensource_horilla_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def horilla_opensource_horilla_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_horilla_opensource_horilla_available",
    "horilla_opensource_horilla_get_info",
    "horilla_opensource_horilla_memory_add",
    "horilla_opensource_horilla_memory_search",
    "horilla_opensource_horilla_run",
]
