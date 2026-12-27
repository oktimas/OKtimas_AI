"""SEB Windows integration for OKTIMAS (2531/550) — lms-platform.

Upstream : https://github.com/safeexambrowser/seb-win-refactoring
License  : MPL-2.0
Tier     : native-offline
Ops      : demo | course_plan | gradebook_policy | lti_check | roster_plan

What OKTIMAS does with it: Locked-down exam browser for Windows.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2531, 'slug': 'safeexambrowser/seb-win-refactoring', 'name': 'SEB Windows', 'license': 'MPL-2.0', 'domain': 'lms-platform', 'summary': 'Locked-down exam browser for Windows.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Mozilla Public License 2.0'}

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


def is_safeexambrowser_seb_win_refactoring_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def safeexambrowser_seb_win_refactoring_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def safeexambrowser_seb_win_refactoring_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def safeexambrowser_seb_win_refactoring_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def safeexambrowser_seb_win_refactoring_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_safeexambrowser_seb_win_refactoring_available",
    "safeexambrowser_seb_win_refactoring_get_info",
    "safeexambrowser_seb_win_refactoring_memory_add",
    "safeexambrowser_seb_win_refactoring_memory_search",
    "safeexambrowser_seb_win_refactoring_run",
]
