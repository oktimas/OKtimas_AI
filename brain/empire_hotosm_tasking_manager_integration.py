"""tasking-manager integration for OKTIMAS (4350/550) — disaster-response.

Upstream : https://github.com/hotosm/tasking-manager
License  : BSD-2-Clause
Tier     : native-offline
Ops      : demo | disaster_plan | intake_check | disaster_budget

What OKTIMAS does with it: tasking-manager (hotosm) — response-workflow plans, form/data checks and coverage budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4350, 'slug': 'hotosm/tasking-manager', 'name': 'tasking-manager', 'license': 'BSD-2-Clause', 'domain': 'disaster-response', 'summary': 'tasking-manager (hotosm) — response-workflow plans, form/data checks and coverage budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-2-Clause (read from LICENSE.md)'}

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


def is_hotosm_tasking_manager_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def hotosm_tasking_manager_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def hotosm_tasking_manager_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def hotosm_tasking_manager_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def hotosm_tasking_manager_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_hotosm_tasking_manager_available",
    "hotosm_tasking_manager_get_info",
    "hotosm_tasking_manager_memory_add",
    "hotosm_tasking_manager_memory_search",
    "hotosm_tasking_manager_run",
]
