"""Hamster integration for OKTIMAS (2502/550) — task-queue.

Upstream : https://github.com/projecthamster/hamster
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | task_queue_plan | queue_check | backlog_budget

What OKTIMAS does with it: Time tracking for the GNOME desktop.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2502, 'slug': 'projecthamster/hamster', 'name': 'Hamster', 'license': 'GPL-3.0', 'domain': 'task-queue', 'summary': 'Time tracking for the GNOME desktop.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU General Public License v3.0'}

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


def is_projecthamster_hamster_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def projecthamster_hamster_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def projecthamster_hamster_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def projecthamster_hamster_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def projecthamster_hamster_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_projecthamster_hamster_available",
    "projecthamster_hamster_get_info",
    "projecthamster_hamster_memory_add",
    "projecthamster_hamster_memory_search",
    "projecthamster_hamster_run",
]
