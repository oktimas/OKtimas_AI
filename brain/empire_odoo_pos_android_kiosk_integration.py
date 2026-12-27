"""odoo/demo-pos integration for OKTIMAS (7010/550) — erp-suite.

Upstream : https://github.com/odoo/pos-android-kiosk
License  : unverified
Tier     : native-offline
Ops      : demo | module_map | erp_ledger_plan | stock_plan | payroll_plan

What OKTIMAS does with it: Demo Pos (odoo) — ERP module plans, data-model checks and rollout budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7010, 'slug': 'odoo/pos-android-kiosk', 'name': 'odoo/demo-pos', 'license': 'unverified', 'domain': 'erp-suite', 'summary': 'Demo Pos (odoo) — ERP module plans, data-model checks and rollout budgets.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_odoo_pos_android_kiosk_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def odoo_pos_android_kiosk_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def odoo_pos_android_kiosk_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def odoo_pos_android_kiosk_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def odoo_pos_android_kiosk_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_odoo_pos_android_kiosk_available",
    "odoo_pos_android_kiosk_get_info",
    "odoo_pos_android_kiosk_memory_add",
    "odoo_pos_android_kiosk_memory_search",
    "odoo_pos_android_kiosk_run",
]
