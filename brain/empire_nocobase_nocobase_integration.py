"""Nocobase integration for OKTIMAS (9950/550) — agent-society.

Upstream : https://github.com/nocobase/nocobase
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | plan | score | vote | episode_stats

What OKTIMAS does with it: NocoBase is the open-source foundation for building business software with AI. With 30+ built-in enterprise capabilities including authentication, permissions, organization management, and approvals, coding agents ship faster and more….

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9950, 'slug': 'nocobase/nocobase', 'name': 'Nocobase', 'license': 'NOASSERTION', 'domain': 'agent-society', 'summary': 'NocoBase is the open-source foundation for building business software with AI. With 30+ built-in enterprise capabilities including authentication, permissions, organization management, and approvals, coding agents ship faster and more….', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_nocobase_nocobase_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def nocobase_nocobase_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def nocobase_nocobase_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def nocobase_nocobase_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def nocobase_nocobase_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_nocobase_nocobase_available",
    "nocobase_nocobase_get_info",
    "nocobase_nocobase_memory_add",
    "nocobase_nocobase_memory_search",
    "nocobase_nocobase_run",
]
