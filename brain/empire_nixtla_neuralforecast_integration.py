"""neuralforecast integration for OKTIMAS (7780/550) — time-series.

Upstream : https://github.com/Nixtla/neuralforecast
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | ts_features | motif_scan | forecast_plan | backtest_stats

What OKTIMAS does with it: Neuralforecast (Nixtla) — feature extraction, motif scans, forecast plans and backtest statistics.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7780, 'slug': 'Nixtla/neuralforecast', 'name': 'neuralforecast', 'license': 'Apache-2.0', 'domain': 'time-series', 'summary': 'Neuralforecast (Nixtla) — feature extraction, motif scans, forecast plans and backtest statistics.', 'link_status': 'metadata-only', 'license_verified': True, 'license_detail': 'Apache-2.0 (metadata from LICENSE)'}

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


def is_nixtla_neuralforecast_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def nixtla_neuralforecast_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def nixtla_neuralforecast_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def nixtla_neuralforecast_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def nixtla_neuralforecast_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_nixtla_neuralforecast_available",
    "nixtla_neuralforecast_get_info",
    "nixtla_neuralforecast_memory_add",
    "nixtla_neuralforecast_memory_search",
    "nixtla_neuralforecast_run",
]
