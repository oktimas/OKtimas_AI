"""photos-web integration for OKTIMAS (8575/550) — photo-management.

Upstream : https://github.com/ente/photos-web
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | photo_plan | photo_metadata_schema | library_plan

What OKTIMAS does with it: photos-web (ente) — library plan, metadata/dedup check and storage budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8575, 'slug': 'ente/photos-web', 'name': 'photos-web', 'license': 'GPL-3.0', 'domain': 'photo-management', 'summary': 'photos-web (ente) — library plan, metadata/dedup check and storage budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_ente_photos_web_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ente_photos_web_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ente_photos_web_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ente_photos_web_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ente_photos_web_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ente_photos_web_available",
    "ente_photos_web_get_info",
    "ente_photos_web_memory_add",
    "ente_photos_web_memory_search",
    "ente_photos_web_run",
]
