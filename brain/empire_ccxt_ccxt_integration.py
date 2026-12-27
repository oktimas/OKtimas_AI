"""ccxt integration for OKTIMAS (5029/550) — trading-infra.

Upstream : https://github.com/ccxt/ccxt
License  : MIT
Tier     : native-offline
Ops      : demo | fix_plan | fix_check | fix_latency_budget

What OKTIMAS does with it: Ccxt (ccxt) — market-data/exchange planning, backtest statistics and risk budgets (paper only).

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5029, 'slug': 'ccxt/ccxt', 'name': 'ccxt', 'license': 'MIT', 'domain': 'trading-infra', 'summary': 'Ccxt (ccxt) — market-data/exchange planning, backtest statistics and risk budgets (paper only).', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE.txt)'}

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


def is_ccxt_ccxt_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ccxt_ccxt_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ccxt_ccxt_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ccxt_ccxt_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ccxt_ccxt_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ccxt_ccxt_available",
    "ccxt_ccxt_get_info",
    "ccxt_ccxt_memory_add",
    "ccxt_ccxt_memory_search",
    "ccxt_ccxt_run",
]
