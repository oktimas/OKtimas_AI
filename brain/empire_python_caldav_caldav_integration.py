"""caldav integration for OKTIMAS (9284/550) — datetime.

Upstream : https://github.com/python-caldav/caldav
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | time_plan | tz_check | duration_budget

What OKTIMAS does with it: caldav — Python CalDAV client for calendar servers (events, todos, recurrence, sync): time plan, timezone check and duration budget. Dual GPL-3.0-or-later OR Apache-2.0; Apache-2.0 option chosen from COPYING.APACHE, clean-room only.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9284, 'slug': 'python-caldav/caldav', 'name': 'caldav', 'license': 'Apache-2.0', 'domain': 'datetime', 'summary': 'caldav — Python CalDAV client for calendar servers (events, todos, recurrence, sync): time plan, timezone check and duration budget. Dual GPL-3.0-or-later OR Apache-2.0; Apache-2.0 option chosen from COPYING.APACHE, clean-room only.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (dual-licensed GPL-3.0-or-later OR Apache-2.0; read from COPYING.APACHE; Apache-2.0 option chosen)'}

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


def is_python_caldav_caldav_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def python_caldav_caldav_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def python_caldav_caldav_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def python_caldav_caldav_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def python_caldav_caldav_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_python_caldav_caldav_available",
    "python_caldav_caldav_get_info",
    "python_caldav_caldav_memory_add",
    "python_caldav_caldav_memory_search",
    "python_caldav_caldav_run",
]
