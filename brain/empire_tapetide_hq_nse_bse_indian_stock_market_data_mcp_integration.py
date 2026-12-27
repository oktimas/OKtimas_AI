"""Nse Bse Indian Stock Market Data MCP integration for OKTIMAS (6714/550) — inference-serving.

Upstream : https://github.com/Tapetide-hq/nse-bse-indian-stock-market-data-mcp
License  : MIT
Tier     : native-offline
Ops      : demo | capacity | quant_plan | config_review

What OKTIMAS does with it: Indian stock market MCP server for NSE & BSE — 62 tools (69 with aliases) for about 8,000 stocks: live quotes, financials, technicals, 346-ratio screener, FII/DII flows, option chains & IV, filings, IPOs & portfolio. Remote (OAuth) or npx.…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6714, 'slug': 'Tapetide-hq/nse-bse-indian-stock-market-data-mcp', 'name': 'Nse Bse Indian Stock Market Data MCP', 'license': 'MIT', 'domain': 'inference-serving', 'summary': 'Indian stock market MCP server for NSE & BSE — 62 tools (69 with aliases) for about 8,000 stocks: live quotes, financials, technicals, 346-ratio screener, FII/DII flows, option chains & IV, filings, IPOs & portfolio. Remote (OAuth) or npx.…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_tapetide_hq_nse_bse_indian_stock_market_data_mcp_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tapetide_hq_nse_bse_indian_stock_market_data_mcp_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tapetide_hq_nse_bse_indian_stock_market_data_mcp_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tapetide_hq_nse_bse_indian_stock_market_data_mcp_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tapetide_hq_nse_bse_indian_stock_market_data_mcp_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_tapetide_hq_nse_bse_indian_stock_market_data_mcp_available",
    "tapetide_hq_nse_bse_indian_stock_market_data_mcp_get_info",
    "tapetide_hq_nse_bse_indian_stock_market_data_mcp_memory_add",
    "tapetide_hq_nse_bse_indian_stock_market_data_mcp_memory_search",
    "tapetide_hq_nse_bse_indian_stock_market_data_mcp_run",
]
