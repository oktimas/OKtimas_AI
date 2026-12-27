"""Perspective integration for OKTIMAS (1494/550) — dataviz.

Upstream : https://github.com/finos/perspective
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | table_plan | table_ui_plan | chart_spec | data_reduction_plan | chart_accessibility

What OKTIMAS does with it: High-performance interactive analytics table and chart engine.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1494, 'slug': 'finos/perspective', 'name': 'Perspective', 'license': 'Apache-2.0', 'domain': 'dataviz', 'summary': 'High-performance interactive analytics table and chart engine.', 'extra_ops': ['table_plan', 'table_ui_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE.md)'}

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


def is_finos_perspective_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def finos_perspective_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def finos_perspective_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def finos_perspective_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def finos_perspective_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_finos_perspective_available",
    "finos_perspective_get_info",
    "finos_perspective_memory_add",
    "finos_perspective_memory_search",
    "finos_perspective_run",
]
