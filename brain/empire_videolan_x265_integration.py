"""x265 integration for OKTIMAS (4221/550) — media-libs.

Upstream : https://github.com/videolan/x265
License  : GPL-2.0
Tier     : native-offline
Ops      : demo | av_plan | av_stream_check | av_budget

What OKTIMAS does with it: x265 (videolan) — codec/mux plans, stream checks and bitrate/quality budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4221, 'slug': 'videolan/x265', 'name': 'x265', 'license': 'GPL-2.0', 'domain': 'media-libs', 'summary': 'x265 (videolan) — codec/mux plans, stream checks and bitrate/quality budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-2.0 (read from COPYING)'}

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


def is_videolan_x265_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def videolan_x265_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def videolan_x265_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def videolan_x265_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def videolan_x265_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_videolan_x265_available",
    "videolan_x265_get_info",
    "videolan_x265_memory_add",
    "videolan_x265_memory_search",
    "videolan_x265_run",
]
