"""rapid7/recog integration for OKTIMAS (8950/550) — attack-surface.

Upstream : https://github.com/rapid7/recog
License  : BSD-2-Clause
Tier     : native-offline
Ops      : demo | scan_scope_check | asset_enum_plan | dns_plan

What OKTIMAS does with it: recog (rapid7) — asset enumeration plans, scope checks and DNS discovery matrices.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8950, 'slug': 'rapid7/recog', 'name': 'rapid7/recog', 'license': 'BSD-2-Clause', 'domain': 'attack-surface', 'summary': 'recog (rapid7) — asset enumeration plans, scope checks and DNS discovery matrices.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-2-Clause (read from COPYING)'}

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


def is_rapid7_recog_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def rapid7_recog_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def rapid7_recog_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def rapid7_recog_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def rapid7_recog_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_rapid7_recog_available",
    "rapid7_recog_get_info",
    "rapid7_recog_memory_add",
    "rapid7_recog_memory_search",
    "rapid7_recog_run",
]
