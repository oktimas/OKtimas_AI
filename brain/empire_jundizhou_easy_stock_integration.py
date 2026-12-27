"""Easy Stock integration for OKTIMAS (146 · jundizhou/easy-stock) — quant-finance.

Upstream : https://github.com/jundizhou/easy-stock
License  : NOASSERTION (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | portfolio_opt | risk_metrics | factor_analysis | backtest_stats

What OKTIMAS does with it: Easy Stock (jundizhou) — portfolio optimisation, risk metrics and backtest stats.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'jundizhou/easy-stock', 'name': 'Easy Stock', 'license': 'NOASSERTION', 'domain': 'quant-finance', 'summary': 'Easy Stock (jundizhou) — portfolio optimisation, risk metrics and backtest stats.', 'extra_ops': [], 'license_verified': False, 'license_detail': '# easy-stock Non-Commercial License', 'link_status': 'ok', 'user_num': 146, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/jundizhou/easy-stock', 'stars': 2145, 'language': 'Go', 'size_kb': 27302, 'default_branch': 'main', 'pushed_at': '2026-12-14T14:12:49Z', 'archived': False, 'w2': True, 'num': 10481}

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


def is_jundizhou_easy_stock_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jundizhou_easy_stock_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jundizhou_easy_stock_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jundizhou_easy_stock_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jundizhou_easy_stock_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_jundizhou_easy_stock_available", "jundizhou_easy_stock_get_info",
    "jundizhou_easy_stock_memory_add", "jundizhou_easy_stock_memory_search", "jundizhou_easy_stock_run",
]
