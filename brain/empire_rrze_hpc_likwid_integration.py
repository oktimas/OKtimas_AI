"""likwid integration for OKTIMAS (5153/550) — profiling.

Upstream : https://github.com/RRZE-HPC/likwid
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | profile_plan | hotspot_report | roofline_check | trace_budget

What OKTIMAS does with it: likwid (RRZE-HPC) — profiling plan, hotspot report, roofline and trace-budget estimation for HPC builds.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5153, 'slug': 'RRZE-HPC/likwid', 'name': 'likwid', 'license': 'GPL-3.0', 'domain': 'profiling', 'summary': 'likwid (RRZE-HPC) — profiling plan, hotspot report, roofline and trace-budget estimation for HPC builds.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from COPYING)'}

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


def is_rrze_hpc_likwid_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def rrze_hpc_likwid_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def rrze_hpc_likwid_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def rrze_hpc_likwid_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def rrze_hpc_likwid_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_rrze_hpc_likwid_available",
    "rrze_hpc_likwid_get_info",
    "rrze_hpc_likwid_memory_add",
    "rrze_hpc_likwid_memory_search",
    "rrze_hpc_likwid_run",
]
