"""Open edX Platform integration for OKTIMAS (1270/550) — lms-platform.

Upstream : https://github.com/openedx/edx-platform
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | course_plan | lti_check | gradebook_policy | roster_plan

What OKTIMAS does with it: MOOC platform with courses, cohorts and XBlock content.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1270, 'slug': 'openedx/edx-platform', 'name': 'Open edX Platform', 'license': 'AGPL-3.0', 'domain': 'lms-platform', 'summary': 'MOOC platform with courses, cohorts and XBlock content.', 'extra_ops': ['course_plan', 'lti_check'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_openedx_edx_platform_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def openedx_edx_platform_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def openedx_edx_platform_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def openedx_edx_platform_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def openedx_edx_platform_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_openedx_edx_platform_available",
    "openedx_edx_platform_get_info",
    "openedx_edx_platform_memory_add",
    "openedx_edx_platform_memory_search",
    "openedx_edx_platform_run",
]
