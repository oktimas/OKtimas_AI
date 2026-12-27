"""ical.js integration for OKTIMAS (9285/550) — datetime.

Upstream : https://github.com/kewisch/ical.js
License  : MPL-2.0
Tier     : native-offline
Ops      : demo | time_plan | tz_check | duration_budget

What OKTIMAS does with it: ical.js — parser/serializer for iCalendar (RFC 5545) and vCard (RFC 6350) data with timezone and recurrence handling: time plan, timezone check and duration budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9285, 'slug': 'kewisch/ical.js', 'name': 'ical.js', 'license': 'MPL-2.0', 'domain': 'datetime', 'summary': 'ical.js — parser/serializer for iCalendar (RFC 5545) and vCard (RFC 6350) data with timezone and recurrence handling: time plan, timezone check and duration budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MPL-2.0 (read from LICENSE)'}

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


def is_kewisch_ical_js_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def kewisch_ical_js_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def kewisch_ical_js_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def kewisch_ical_js_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def kewisch_ical_js_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_kewisch_ical_js_available",
    "kewisch_ical_js_get_info",
    "kewisch_ical_js_memory_add",
    "kewisch_ical_js_memory_search",
    "kewisch_ical_js_run",
]
