"""SuiteCRM integration for OKTIMAS (7643/550) — crm-helpdesk.

Upstream : https://github.com/salesagility/SuiteCRM
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | crm_plan | pipeline_check | ticket_budget

What OKTIMAS does with it: SuiteCRM (salesagility) — CRM plans, pipeline checks and ticket budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7643, 'slug': 'salesagility/SuiteCRM', 'name': 'SuiteCRM', 'license': 'AGPL-3.0', 'domain': 'crm-helpdesk', 'summary': 'SuiteCRM (salesagility) — CRM plans, pipeline checks and ticket budgets.', 'link_status': 'metadata-only', 'license_verified': True, 'license_detail': 'AGPL-3.0 (metadata from LICENSE.txt)'}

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


def is_salesagility_suitecrm_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def salesagility_suitecrm_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def salesagility_suitecrm_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def salesagility_suitecrm_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def salesagility_suitecrm_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_salesagility_suitecrm_available",
    "salesagility_suitecrm_get_info",
    "salesagility_suitecrm_memory_add",
    "salesagility_suitecrm_memory_search",
    "salesagility_suitecrm_run",
]
