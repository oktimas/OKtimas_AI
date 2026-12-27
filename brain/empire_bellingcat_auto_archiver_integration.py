"""Auto Archiver integration for OKTIMAS (2282/550) — web-archive.

Upstream : https://github.com/bellingcat/auto-archiver
License  : MIT
Tier     : native-offline
Ops      : demo | warc_plan | replay_plan | archive_plan | page_diff

What OKTIMAS does with it: Automatically archives URLs and social posts.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2282, 'slug': 'bellingcat/auto-archiver', 'name': 'Auto Archiver', 'license': 'MIT', 'domain': 'web-archive', 'summary': 'Automatically archives URLs and social posts.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_bellingcat_auto_archiver_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def bellingcat_auto_archiver_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def bellingcat_auto_archiver_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def bellingcat_auto_archiver_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def bellingcat_auto_archiver_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_bellingcat_auto_archiver_available",
    "bellingcat_auto_archiver_get_info",
    "bellingcat_auto_archiver_memory_add",
    "bellingcat_auto_archiver_memory_search",
    "bellingcat_auto_archiver_run",
]
