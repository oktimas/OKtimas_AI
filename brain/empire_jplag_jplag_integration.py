"""JPlag integration for OKTIMAS (6087/550) — lms-platform.

Upstream : https://github.com/jplag/JPlag
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | course_plan | gradebook_policy | lti_check | roster_plan

What OKTIMAS does with it: JPlag (jplag) — course/roster plans, LTI checks and grading policies.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6087, 'slug': 'jplag/JPlag', 'name': 'JPlag', 'license': 'GPL-3.0', 'domain': 'lms-platform', 'summary': 'JPlag (jplag) — course/roster plans, LTI checks and grading policies.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_jplag_jplag_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jplag_jplag_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jplag_jplag_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jplag_jplag_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jplag_jplag_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jplag_jplag_available",
    "jplag_jplag_get_info",
    "jplag_jplag_memory_add",
    "jplag_jplag_memory_search",
    "jplag_jplag_run",
]
