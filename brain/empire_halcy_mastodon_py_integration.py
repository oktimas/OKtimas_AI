"""Mastodon.py integration for OKTIMAS (880/550) — social-capture.

Upstream : https://github.com/halcy/Mastodon.py
License  : MIT
Tier     : native-offline
Ops      : demo | profile_export_plan | media_plan | transcript_plan | social_search_plan

What OKTIMAS does with it: Python client for the Mastodon API.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 880, 'slug': 'halcy/Mastodon.py', 'name': 'Mastodon.py', 'license': 'MIT', 'domain': 'social-capture', 'summary': 'Python client for the Mastodon API.', 'extra_ops': ['profile_export_plan'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_halcy_mastodon_py_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def halcy_mastodon_py_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def halcy_mastodon_py_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def halcy_mastodon_py_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def halcy_mastodon_py_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_halcy_mastodon_py_available",
    "halcy_mastodon_py_get_info",
    "halcy_mastodon_py_memory_add",
    "halcy_mastodon_py_memory_search",
    "halcy_mastodon_py_run",
]
