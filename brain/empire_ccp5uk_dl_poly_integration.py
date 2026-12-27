"""dl-poly integration for OKTIMAS (3799/550) — materials-md.

Upstream : https://github.com/ccp5UK/dl-poly
License  : LGPL-3.0
Tier     : native-offline
Ops      : demo | md_plan | md_system_check | md_budget

What OKTIMAS does with it: Dl-poly (ccp5UK) — MD run plans, system sanity checks and compute budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3799, 'slug': 'ccp5UK/dl-poly', 'name': 'dl-poly', 'license': 'LGPL-3.0', 'domain': 'materials-md', 'summary': 'Dl-poly (ccp5UK) — MD run plans, system sanity checks and compute budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'LGPL-3.0 (read from LICENSE)'}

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


def is_ccp5uk_dl_poly_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ccp5uk_dl_poly_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ccp5uk_dl_poly_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ccp5uk_dl_poly_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ccp5uk_dl_poly_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ccp5uk_dl_poly_available",
    "ccp5uk_dl_poly_get_info",
    "ccp5uk_dl_poly_memory_add",
    "ccp5uk_dl_poly_memory_search",
    "ccp5uk_dl_poly_run",
]
