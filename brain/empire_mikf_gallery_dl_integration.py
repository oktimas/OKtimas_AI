"""gallery-dl integration for OKTIMAS (874/550) — social-capture.

Upstream : https://github.com/mikf/gallery-dl
License  : GPL-2.0
Tier     : native-offline
Ops      : demo | media_plan | transcript_plan | profile_export_plan | social_search_plan

What OKTIMAS does with it: Image gallery downloader covering many image-hosting sites.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 874, 'slug': 'mikf/gallery-dl', 'name': 'gallery-dl', 'license': 'GPL-2.0', 'domain': 'social-capture', 'summary': 'Image gallery downloader covering many image-hosting sites.', 'extra_ops': ['media_plan'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'GPL-2.0 (read from LICENSE)'}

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


def is_mikf_gallery_dl_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mikf_gallery_dl_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mikf_gallery_dl_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mikf_gallery_dl_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mikf_gallery_dl_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mikf_gallery_dl_available",
    "mikf_gallery_dl_get_info",
    "mikf_gallery_dl_memory_add",
    "mikf_gallery_dl_memory_search",
    "mikf_gallery_dl_run",
]
