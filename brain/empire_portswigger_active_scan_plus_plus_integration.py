"""PortSwigger/active-scan-plus-plus integration for OKTIMAS (8922/550) — web-pentest.

Upstream : https://github.com/PortSwigger/active-scan-plus-plus
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | pentest_plan | request_check | pentest_budget

What OKTIMAS does with it: active-scan-plus-plus (PortSwigger) — web assessment plans, request/response checks and test budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8922, 'slug': 'PortSwigger/active-scan-plus-plus', 'name': 'PortSwigger/active-scan-plus-plus', 'license': 'Apache-2.0', 'domain': 'web-pentest', 'summary': 'active-scan-plus-plus (PortSwigger) — web assessment plans, request/response checks and test budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_portswigger_active_scan_plus_plus_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def portswigger_active_scan_plus_plus_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def portswigger_active_scan_plus_plus_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def portswigger_active_scan_plus_plus_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def portswigger_active_scan_plus_plus_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_portswigger_active_scan_plus_plus_available",
    "portswigger_active_scan_plus_plus_get_info",
    "portswigger_active_scan_plus_plus_memory_add",
    "portswigger_active_scan_plus_plus_memory_search",
    "portswigger_active_scan_plus_plus_run",
]
