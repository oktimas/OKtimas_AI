"""Homebox integration for OKTIMAS (2555/550) — self-hosting.

Upstream : https://github.com/sysadminsmedia/homebox
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | deploy_plan | service_catalog | rollback_plan

What OKTIMAS does with it: Home inventory management app.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2555, 'slug': 'sysadminsmedia/homebox', 'name': 'Homebox', 'license': 'AGPL-3.0', 'domain': 'self-hosting', 'summary': 'Home inventory management app.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_sysadminsmedia_homebox_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def sysadminsmedia_homebox_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def sysadminsmedia_homebox_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def sysadminsmedia_homebox_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def sysadminsmedia_homebox_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_sysadminsmedia_homebox_available",
    "sysadminsmedia_homebox_get_info",
    "sysadminsmedia_homebox_memory_add",
    "sysadminsmedia_homebox_memory_search",
    "sysadminsmedia_homebox_run",
]
