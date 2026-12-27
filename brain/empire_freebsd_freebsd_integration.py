"""freebsd integration for OKTIMAS (5441/550) — os-kernel.

Upstream : https://github.com/freebsd/freebsd
License  : unverified
Tier     : native-offline
Ops      : demo | kernel_plan | iso_plan | syscall_plan | boot_budget

What OKTIMAS does with it: Freebsd (freebsd) — kernel feature plan, image sizing, syscall-table and boot-time budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5441, 'slug': 'freebsd/freebsd', 'name': 'freebsd', 'license': 'unverified', 'domain': 'os-kernel', 'summary': 'Freebsd (freebsd) — kernel feature plan, image sizing, syscall-table and boot-time budgets.', 'link_status': 'redirect', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_freebsd_freebsd_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def freebsd_freebsd_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def freebsd_freebsd_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def freebsd_freebsd_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def freebsd_freebsd_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_freebsd_freebsd_available",
    "freebsd_freebsd_get_info",
    "freebsd_freebsd_memory_add",
    "freebsd_freebsd_memory_search",
    "freebsd_freebsd_run",
]
