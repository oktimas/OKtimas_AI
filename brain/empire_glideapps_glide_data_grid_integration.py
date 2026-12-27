"""Glide Data Grid integration for OKTIMAS (1498/550) — dataviz.

Upstream : https://github.com/glideapps/glide-data-grid
License  : MIT
Tier     : native-offline
Ops      : demo | table_plan | table_ui_plan | chart_spec | data_reduction_plan | chart_accessibility

What OKTIMAS does with it: Fast canvas-based data grid for large tabular datasets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1498, 'slug': 'glideapps/glide-data-grid', 'name': 'Glide Data Grid', 'license': 'MIT', 'domain': 'dataviz', 'summary': 'Fast canvas-based data grid for large tabular datasets.', 'extra_ops': ['table_plan', 'table_ui_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_glideapps_glide_data_grid_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def glideapps_glide_data_grid_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def glideapps_glide_data_grid_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def glideapps_glide_data_grid_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def glideapps_glide_data_grid_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_glideapps_glide_data_grid_available",
    "glideapps_glide_data_grid_get_info",
    "glideapps_glide_data_grid_memory_add",
    "glideapps_glide_data_grid_memory_search",
    "glideapps_glide_data_grid_run",
]
