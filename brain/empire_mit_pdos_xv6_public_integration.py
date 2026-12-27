"""xv6-public integration for OKTIMAS (5433/550) — os-kernel.

Upstream : https://github.com/mit-pdos/xv6-public
License  : MIT
Tier     : native-offline
Ops      : demo | kernel_plan | iso_plan | syscall_plan | boot_budget

What OKTIMAS does with it: Xv6 Public (mit-pdos) — kernel feature plan, image sizing, syscall-table and boot-time budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5433, 'slug': 'mit-pdos/xv6-public', 'name': 'xv6-public', 'license': 'MIT', 'domain': 'os-kernel', 'summary': 'Xv6 Public (mit-pdos) — kernel feature plan, image sizing, syscall-table and boot-time budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_mit_pdos_xv6_public_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mit_pdos_xv6_public_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mit_pdos_xv6_public_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mit_pdos_xv6_public_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mit_pdos_xv6_public_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mit_pdos_xv6_public_available",
    "mit_pdos_xv6_public_get_info",
    "mit_pdos_xv6_public_memory_add",
    "mit_pdos_xv6_public_memory_search",
    "mit_pdos_xv6_public_run",
]
