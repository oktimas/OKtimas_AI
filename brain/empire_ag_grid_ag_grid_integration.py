"""AG Grid integration for OKTIMAS (1495/550) — dataviz.

Upstream : https://github.com/ag-grid/ag-grid
License  : unverified
Tier     : native-offline
Ops      : demo | table_plan | table_ui_plan | chart_spec | data_reduction_plan | chart_accessibility

What OKTIMAS does with it: Enterprise data grid with virtualisation, grouping and pivoting.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1495, 'slug': 'ag-grid/ag-grid', 'name': 'AG Grid', 'license': 'unverified', 'domain': 'dataviz', 'summary': 'Enterprise data grid with virtualisation, grouping and pivoting.', 'extra_ops': ['table_plan', 'table_ui_plan'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_ag_grid_ag_grid_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ag_grid_ag_grid_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ag_grid_ag_grid_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ag_grid_ag_grid_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ag_grid_ag_grid_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ag_grid_ag_grid_available",
    "ag_grid_ag_grid_get_info",
    "ag_grid_ag_grid_memory_add",
    "ag_grid_ag_grid_memory_search",
    "ag_grid_ag_grid_run",
]
