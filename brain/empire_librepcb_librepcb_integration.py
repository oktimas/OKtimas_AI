"""LibrePCB integration for OKTIMAS (8334/550) — 3d-cad.

Upstream : https://github.com/LibrePCB/LibrePCB
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | mesh_plan | cad_format_check | cad_export_plan

What OKTIMAS does with it: LibrePCB (LibrePCB) — geometry plan, unit/tolerance check and export-format review.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8334, 'slug': 'LibrePCB/LibrePCB', 'name': 'LibrePCB', 'license': 'GPL-3.0', 'domain': '3d-cad', 'summary': 'LibrePCB (LibrePCB) — geometry plan, unit/tolerance check and export-format review.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE.txt)'}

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


def is_librepcb_librepcb_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def librepcb_librepcb_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def librepcb_librepcb_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def librepcb_librepcb_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def librepcb_librepcb_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_librepcb_librepcb_available",
    "librepcb_librepcb_get_info",
    "librepcb_librepcb_memory_add",
    "librepcb_librepcb_memory_search",
    "librepcb_librepcb_run",
]
