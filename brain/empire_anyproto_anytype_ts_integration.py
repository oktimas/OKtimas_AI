"""Anytype integration for OKTIMAS (2268/550) — notes.

Upstream : https://github.com/anyproto/anytype-ts
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | notes_plan | md_check | notes_budget

What OKTIMAS does with it: Local-first, encrypted knowledge and object-based notes.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2268, 'slug': 'anyproto/anytype-ts', 'name': 'Anytype', 'license': 'NOASSERTION', 'domain': 'notes', 'summary': 'Local-first, encrypted knowledge and object-based notes.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: Other'}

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


def is_anyproto_anytype_ts_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def anyproto_anytype_ts_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def anyproto_anytype_ts_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def anyproto_anytype_ts_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def anyproto_anytype_ts_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_anyproto_anytype_ts_available",
    "anyproto_anytype_ts_get_info",
    "anyproto_anytype_ts_memory_add",
    "anyproto_anytype_ts_memory_search",
    "anyproto_anytype_ts_run",
]
