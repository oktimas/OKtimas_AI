"""wings integration for OKTIMAS (3630/550) — 3d-cad.

Upstream : https://github.com/dgud/wings
License  : unverified
Tier     : native-offline
Ops      : demo | mesh_plan | cad_format_check | cad_export_plan

What OKTIMAS does with it: Wings (dgud) — mesh repair/decimation planning, CAD format validation and export planning.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3630, 'slug': 'dgud/wings', 'name': 'wings', 'license': 'unverified', 'domain': '3d-cad', 'summary': 'Wings (dgud) — mesh repair/decimation planning, CAD format validation and export planning.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_dgud_wings_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def dgud_wings_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def dgud_wings_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def dgud_wings_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def dgud_wings_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_dgud_wings_available",
    "dgud_wings_get_info",
    "dgud_wings_memory_add",
    "dgud_wings_memory_search",
    "dgud_wings_run",
]
