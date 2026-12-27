"""src integration for OKTIMAS (5442/550) — os-kernel.

Upstream : https://github.com/NetBSD/src
License  : unverified
Tier     : native-offline
Ops      : demo | kernel_plan | iso_plan | syscall_plan | boot_budget

What OKTIMAS does with it: Src (NetBSD) — kernel feature plan, image sizing, syscall-table and boot-time budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5442, 'slug': 'NetBSD/src', 'name': 'src', 'license': 'unverified', 'domain': 'os-kernel', 'summary': 'Src (NetBSD) — kernel feature plan, image sizing, syscall-table and boot-time budgets.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_netbsd_src_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def netbsd_src_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def netbsd_src_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def netbsd_src_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def netbsd_src_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_netbsd_src_available",
    "netbsd_src_get_info",
    "netbsd_src_memory_add",
    "netbsd_src_memory_search",
    "netbsd_src_run",
]
