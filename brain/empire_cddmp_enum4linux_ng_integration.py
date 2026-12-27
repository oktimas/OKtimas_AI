"""cddmp/enum4linux-ng integration for OKTIMAS (8720/550) — active-directory-attack.

Upstream : https://github.com/cddmp/enum4linux-ng
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | ad_attack_plan | ad_exposure_check | ad_sim_budget

What OKTIMAS does with it: enum4linux-ng (cddmp) — AD attack-path plans, exposure checks and simulation budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8720, 'slug': 'cddmp/enum4linux-ng', 'name': 'cddmp/enum4linux-ng', 'license': 'GPL-3.0', 'domain': 'active-directory-attack', 'summary': 'enum4linux-ng (cddmp) — AD attack-path plans, exposure checks and simulation budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_cddmp_enum4linux_ng_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def cddmp_enum4linux_ng_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def cddmp_enum4linux_ng_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def cddmp_enum4linux_ng_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def cddmp_enum4linux_ng_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_cddmp_enum4linux_ng_available",
    "cddmp_enum4linux_ng_get_info",
    "cddmp_enum4linux_ng_memory_add",
    "cddmp_enum4linux_ng_memory_search",
    "cddmp_enum4linux_ng_run",
]
