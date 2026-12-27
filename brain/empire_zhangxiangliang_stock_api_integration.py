"""Stock API integration for OKTIMAS (228 · zhangxiangliang/stock-api) — quant-finance.

Upstream : https://github.com/zhangxiangliang/stock-api
License  : MIT
Tier     : native-offline
Ops      : demo | portfolio_opt | risk_metrics | factor_analysis | backtest_stats

What OKTIMAS does with it: 查询 A 股、美股、港股与场内基金行情，并通过 Node.js、浏览器、CLI 或 MCP 快速接入。 — portfolio optimisation, risk metrics and backtest stats.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'zhangxiangliang/stock-api', 'name': 'Stock API', 'license': 'MIT', 'domain': 'quant-finance', 'summary': '查询 A 股、美股、港股与场内基金行情，并通过 Node.js、浏览器、CLI 或 MCP 快速接入。 — portfolio optimisation, risk metrics and backtest stats.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 228, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/zhangxiangliang/stock-api', 'stars': 2023, 'language': 'TypeScript', 'size_kb': 32924, 'default_branch': 'main', 'pushed_at': '2026-12-20T07:00:05Z', 'archived': False, 'w2': True, 'num': 10559}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_zhangxiangliang_stock_api_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def zhangxiangliang_stock_api_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def zhangxiangliang_stock_api_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def zhangxiangliang_stock_api_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def zhangxiangliang_stock_api_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_zhangxiangliang_stock_api_available", "zhangxiangliang_stock_api_get_info",
    "zhangxiangliang_stock_api_memory_add", "zhangxiangliang_stock_api_memory_search", "zhangxiangliang_stock_api_run",
]
