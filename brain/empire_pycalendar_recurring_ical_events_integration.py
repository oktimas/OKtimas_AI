"""recurring-ical-events integration for OKTIMAS (3998/550) — datetime.

Upstream : https://github.com/PyCalendar/recurring-ical-events
License  : LGPL-3.0
Tier     : native-offline
Ops      : demo | time_plan | tz_check | duration_budget

What OKTIMAS does with it: Recurring-ical-events (PyCalendar) — date/time handling plans, timezone checks and duration budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3998, 'slug': 'PyCalendar/recurring-ical-events', 'name': 'recurring-ical-events', 'license': 'LGPL-3.0', 'domain': 'datetime', 'summary': 'Recurring-ical-events (PyCalendar) — date/time handling plans, timezone checks and duration budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'LGPL-3.0 (read from LICENSE)'}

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


def is_pycalendar_recurring_ical_events_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pycalendar_recurring_ical_events_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pycalendar_recurring_ical_events_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pycalendar_recurring_ical_events_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pycalendar_recurring_ical_events_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_pycalendar_recurring_ical_events_available",
    "pycalendar_recurring_ical_events_get_info",
    "pycalendar_recurring_ical_events_memory_add",
    "pycalendar_recurring_ical_events_memory_search",
    "pycalendar_recurring_ical_events_run",
]
