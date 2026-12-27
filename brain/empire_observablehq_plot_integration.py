"""Observable Plot integration for OKTIMAS (1489/550) — dataviz.

Upstream : https://github.com/observablehq/plot
License  : unverified
Tier     : native-offline
Ops      : demo | chart_spec | chart_accessibility | data_reduction_plan | table_plan

What OKTIMAS does with it: Concise JavaScript charting built on D3 primitives.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1489, 'slug': 'observablehq/plot', 'name': 'Observable Plot', 'license': 'unverified', 'domain': 'dataviz', 'summary': 'Concise JavaScript charting built on D3 primitives.', 'extra_ops': ['chart_spec', 'chart_accessibility'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_observablehq_plot_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def observablehq_plot_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def observablehq_plot_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def observablehq_plot_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def observablehq_plot_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_observablehq_plot_available",
    "observablehq_plot_get_info",
    "observablehq_plot_memory_add",
    "observablehq_plot_memory_search",
    "observablehq_plot_run",
]
