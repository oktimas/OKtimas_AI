"""RawSpeed integration for OKTIMAS (2314/550) — photo-management.

Upstream : https://github.com/darktable-org/rawspeed
License  : LGPL-2.1
Tier     : native-offline
Ops      : demo | photo_plan | photo_metadata_schema | library_plan

What OKTIMAS does with it: Fast RAW decoder library.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2314, 'slug': 'darktable-org/rawspeed', 'name': 'RawSpeed', 'license': 'LGPL-2.1', 'domain': 'photo-management', 'summary': 'Fast RAW decoder library.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Lesser General Public License v2.1'}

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


def is_darktable_org_rawspeed_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def darktable_org_rawspeed_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def darktable_org_rawspeed_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def darktable_org_rawspeed_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def darktable_org_rawspeed_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_darktable_org_rawspeed_available",
    "darktable_org_rawspeed_get_info",
    "darktable_org_rawspeed_memory_add",
    "darktable_org_rawspeed_memory_search",
    "darktable_org_rawspeed_run",
]
