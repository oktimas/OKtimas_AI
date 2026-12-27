"""icalendar integration for OKTIMAS (717/9727) — datetime.

Upstream : https://github.com/PyCalendar/icalendar
License  : BSD-2-Clause [read from the upstream LICENSE file]
Tier     : native-offline
Ops      : demo | time_plan | tz_check | duration_budget

What OKTIMAS does with it: Icalendar (collective) — date/time handling plans, timezone checks and duration budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared impl modules; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'PyCalendar/icalendar', 'name': 'icalendar', 'license': 'BSD-2-Clause', 'domain': 'datetime', 'summary': 'Icalendar (collective) — date/time handling plans, timezone checks and duration budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'BSD-2-Clause (read from LICENSE.rst)', 'link_status': 'ok', 'user_num': 717, 'list_id': '948', 'source': 'user list 948 (2026-12-10)', 'flag': '', 'num': 9308, 'license_source': 'file', 'listed_as': 'collective/icalendar', 'renamed_upstream': True, 'url': 'https://github.com/PyCalendar/icalendar'}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "license_source": SPEC.get("license_source", "none"),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_pycalendar_icalendar_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pycalendar_icalendar_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pycalendar_icalendar_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pycalendar_icalendar_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pycalendar_icalendar_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_pycalendar_icalendar_available",
    "pycalendar_icalendar_get_info",
    "pycalendar_icalendar_memory_add",
    "pycalendar_icalendar_memory_search",
    "pycalendar_icalendar_run",
]
