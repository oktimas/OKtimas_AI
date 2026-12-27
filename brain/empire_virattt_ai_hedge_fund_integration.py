"""ai-hedge-fund integration for OKTIMAS (7657/550) — quant-finance.

Upstream : https://github.com/virattt/ai-hedge-fund
License  : MIT
Tier     : native-offline
Ops      : demo | portfolio_opt | risk_metrics | factor_analysis | backtest_stats

What OKTIMAS does with it: Ai-hedge-fund (virattt) — portfolio optimisation, risk metrics, factor analysis and backtest statistics.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7657, 'slug': 'virattt/ai-hedge-fund', 'name': 'ai-hedge-fund', 'license': 'MIT', 'domain': 'quant-finance', 'summary': 'Ai-hedge-fund (virattt) — portfolio optimisation, risk metrics, factor analysis and backtest statistics.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (clone from LICENSE)'}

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


def is_virattt_ai_hedge_fund_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def virattt_ai_hedge_fund_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def virattt_ai_hedge_fund_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def virattt_ai_hedge_fund_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def virattt_ai_hedge_fund_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_virattt_ai_hedge_fund_available",
    "virattt_ai_hedge_fund_get_info",
    "virattt_ai_hedge_fund_memory_add",
    "virattt_ai_hedge_fund_memory_search",
    "virattt_ai_hedge_fund_run",
]
