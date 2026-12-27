"""aboul3la/Sublist3r integration for OKTIMAS (8673/550) — attack-surface.

Upstream : https://github.com/aboul3la/Sublist3r
License  : GPL-2.0
Tier     : native-offline
Ops      : demo | scan_scope_check | asset_enum_plan | dns_plan

What OKTIMAS does with it: Sublist3r (aboul3la) — asset enumeration plans, scope checks and DNS discovery matrices.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8673, 'slug': 'aboul3la/Sublist3r', 'name': 'aboul3la/Sublist3r', 'license': 'GPL-2.0', 'domain': 'attack-surface', 'summary': 'Sublist3r (aboul3la) — asset enumeration plans, scope checks and DNS discovery matrices.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-2.0 (read from LICENSE)'}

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


def is_aboul3la_sublist3r_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def aboul3la_sublist3r_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def aboul3la_sublist3r_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def aboul3la_sublist3r_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def aboul3la_sublist3r_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_aboul3la_sublist3r_available",
    "aboul3la_sublist3r_get_info",
    "aboul3la_sublist3r_memory_add",
    "aboul3la_sublist3r_memory_search",
    "aboul3la_sublist3r_run",
]
