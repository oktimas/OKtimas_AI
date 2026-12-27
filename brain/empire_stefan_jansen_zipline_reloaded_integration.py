"""zipline-reloaded integration for OKTIMAS (7791/550) — quant-finance.

Upstream : https://github.com/stefan-jansen/zipline-reloaded
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | portfolio_opt | risk_metrics | factor_analysis | backtest_stats

What OKTIMAS does with it: Zipline-reloaded (stefan-jansen) — portfolio optimisation, risk metrics, factor analysis and backtest statistics.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7791, 'slug': 'stefan-jansen/zipline-reloaded', 'name': 'zipline-reloaded', 'license': 'Apache-2.0', 'domain': 'quant-finance', 'summary': 'Zipline-reloaded (stefan-jansen) — portfolio optimisation, risk metrics, factor analysis and backtest statistics.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (clone from LICENSE)'}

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


def is_stefan_jansen_zipline_reloaded_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def stefan_jansen_zipline_reloaded_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def stefan_jansen_zipline_reloaded_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def stefan_jansen_zipline_reloaded_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def stefan_jansen_zipline_reloaded_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_stefan_jansen_zipline_reloaded_available",
    "stefan_jansen_zipline_reloaded_get_info",
    "stefan_jansen_zipline_reloaded_memory_add",
    "stefan_jansen_zipline_reloaded_memory_search",
    "stefan_jansen_zipline_reloaded_run",
]
