"""chronos-forecasting integration for OKTIMAS (7781/550) — time-series.

Upstream : https://github.com/amazon-science/chronos-forecasting
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | ts_features | motif_scan | forecast_plan | backtest_stats

What OKTIMAS does with it: Chronos-forecasting (amazon-science) — feature extraction, motif scans, forecast plans and backtest statistics.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7781, 'slug': 'amazon-science/chronos-forecasting', 'name': 'chronos-forecasting', 'license': 'Apache-2.0', 'domain': 'time-series', 'summary': 'Chronos-forecasting (amazon-science) — feature extraction, motif scans, forecast plans and backtest statistics.', 'link_status': 'metadata-only', 'license_verified': True, 'license_detail': 'Apache-2.0 (metadata from LICENSE)'}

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


def is_amazon_science_chronos_forecasting_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def amazon_science_chronos_forecasting_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def amazon_science_chronos_forecasting_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def amazon_science_chronos_forecasting_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def amazon_science_chronos_forecasting_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_amazon_science_chronos_forecasting_available",
    "amazon_science_chronos_forecasting_get_info",
    "amazon_science_chronos_forecasting_memory_add",
    "amazon_science_chronos_forecasting_memory_search",
    "amazon_science_chronos_forecasting_run",
]
