"""khan-exercises integration for OKTIMAS (3959/550) — lms-platform.

Upstream : https://github.com/Khan/khan-exercises
License  : unverified
Tier     : native-offline
Ops      : demo | course_plan | gradebook_policy | lti_check | roster_plan

What OKTIMAS does with it: Khan-exercises (Khan) — course/roster plans, LTI checks and gradebook policy.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3959, 'slug': 'Khan/khan-exercises', 'name': 'khan-exercises', 'license': 'unverified', 'domain': 'lms-platform', 'summary': 'Khan-exercises (Khan) — course/roster plans, LTI checks and gradebook policy.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_khan_khan_exercises_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def khan_khan_exercises_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def khan_khan_exercises_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def khan_khan_exercises_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def khan_khan_exercises_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_khan_khan_exercises_available",
    "khan_khan_exercises_get_info",
    "khan_khan_exercises_memory_add",
    "khan_khan_exercises_memory_search",
    "khan_khan_exercises_run",
]
