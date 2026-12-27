"""Heritrix integration for OKTIMAS (895/550) — web-archive.

Upstream : https://github.com/internetarchive/heritrix3
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | warc_plan | replay_plan | archive_plan | page_diff

What OKTIMAS does with it: Internet Archive's archival web crawler (Heritrix 3).

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 895, 'slug': 'internetarchive/heritrix3', 'name': 'Heritrix', 'license': 'Apache-2.0', 'domain': 'web-archive', 'summary': "Internet Archive's archival web crawler (Heritrix 3).", 'extra_ops': ['warc_plan'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_internetarchive_heritrix3_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def internetarchive_heritrix3_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def internetarchive_heritrix3_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def internetarchive_heritrix3_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def internetarchive_heritrix3_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_internetarchive_heritrix3_available",
    "internetarchive_heritrix3_get_info",
    "internetarchive_heritrix3_memory_add",
    "internetarchive_heritrix3_memory_search",
    "internetarchive_heritrix3_run",
]
