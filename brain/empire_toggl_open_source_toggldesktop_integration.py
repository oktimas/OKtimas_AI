"""Toggl Desktop integration for OKTIMAS (2572/550) — task-queue.

Upstream : https://github.com/toggl-open-source/toggldesktop
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | task_queue_plan | queue_check | backlog_budget

What OKTIMAS does with it: Desktop time-tracking app.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2572, 'slug': 'toggl-open-source/toggldesktop', 'name': 'Toggl Desktop', 'license': 'BSD-3-Clause', 'domain': 'task-queue', 'summary': 'Desktop time-tracking app.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD 3-Clause "New" or "Revised" License'}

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


def is_toggl_open_source_toggldesktop_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def toggl_open_source_toggldesktop_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def toggl_open_source_toggldesktop_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def toggl_open_source_toggldesktop_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def toggl_open_source_toggldesktop_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_toggl_open_source_toggldesktop_available",
    "toggl_open_source_toggldesktop_get_info",
    "toggl_open_source_toggldesktop_memory_add",
    "toggl_open_source_toggldesktop_memory_search",
    "toggl_open_source_toggldesktop_run",
]
