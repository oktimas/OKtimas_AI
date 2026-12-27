"""Gronx integration for OKTIMAS (7197/550) — config-format.

Upstream : https://github.com/adenvt/gronx
License  : unverified
Tier     : native-offline
Ops      : demo | config_validate | schema_diff_plan | yaml_risk_check

What OKTIMAS does with it: Gronx (adenvt) — config validation and schema-diff planning.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7197, 'slug': 'adenvt/gronx', 'name': 'Gronx', 'license': 'unverified', 'domain': 'config-format', 'summary': 'Gronx (adenvt) — config validation and schema-diff planning.', 'link_status': 'missing', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_adenvt_gronx_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def adenvt_gronx_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def adenvt_gronx_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def adenvt_gronx_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def adenvt_gronx_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_adenvt_gronx_available",
    "adenvt_gronx_get_info",
    "adenvt_gronx_memory_add",
    "adenvt_gronx_memory_search",
    "adenvt_gronx_run",
]
