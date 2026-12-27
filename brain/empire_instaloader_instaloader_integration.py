"""Instaloader integration for OKTIMAS (876/550) — social-capture.

Upstream : https://github.com/instaloader/instaloader
License  : MIT
Tier     : native-offline
Ops      : demo | profile_export_plan | media_plan | transcript_plan | social_search_plan

What OKTIMAS does with it: Download Instagram profiles, posts and their metadata.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 876, 'slug': 'instaloader/instaloader', 'name': 'Instaloader', 'license': 'MIT', 'domain': 'social-capture', 'summary': 'Download Instagram profiles, posts and their metadata.', 'extra_ops': ['profile_export_plan'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_instaloader_instaloader_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def instaloader_instaloader_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def instaloader_instaloader_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def instaloader_instaloader_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def instaloader_instaloader_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_instaloader_instaloader_available",
    "instaloader_instaloader_get_info",
    "instaloader_instaloader_memory_add",
    "instaloader_instaloader_memory_search",
    "instaloader_instaloader_run",
]
