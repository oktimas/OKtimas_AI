"""libretime integration for OKTIMAS (5615/550) — music-library.

Upstream : https://github.com/LibreTime/libretime
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | tag_plan | library_scan

What OKTIMAS does with it: Libretime (LibreTime) — library scan/tag plan and collection stats.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5615, 'slug': 'LibreTime/libretime', 'name': 'libretime', 'license': 'AGPL-3.0', 'domain': 'music-library', 'summary': 'Libretime (LibreTime) — library scan/tag plan and collection stats.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE)'}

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


def is_libretime_libretime_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def libretime_libretime_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def libretime_libretime_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def libretime_libretime_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def libretime_libretime_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_libretime_libretime_available",
    "libretime_libretime_get_info",
    "libretime_libretime_memory_add",
    "libretime_libretime_memory_search",
    "libretime_libretime_run",
]
