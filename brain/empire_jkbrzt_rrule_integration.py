"""rrule integration for OKTIMAS (9286/550) — datetime.

Upstream : https://github.com/jkbrzt/rrule
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | time_plan | tz_check | duration_budget

What OKTIMAS does with it: rrule — JavaScript recurrence-rule library for iCalendar RRULE, EXDATE and RDATE expansion: time plan, timezone check and duration budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9286, 'slug': 'jkbrzt/rrule', 'name': 'rrule', 'license': 'BSD-3-Clause', 'domain': 'datetime', 'summary': 'rrule — JavaScript recurrence-rule library for iCalendar RRULE, EXDATE and RDATE expansion: time plan, timezone check and duration budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENCE)'}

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


def is_jkbrzt_rrule_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jkbrzt_rrule_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jkbrzt_rrule_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jkbrzt_rrule_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jkbrzt_rrule_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jkbrzt_rrule_available",
    "jkbrzt_rrule_get_info",
    "jkbrzt_rrule_memory_add",
    "jkbrzt_rrule_memory_search",
    "jkbrzt_rrule_run",
]
