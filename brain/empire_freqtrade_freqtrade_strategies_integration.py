"""freqtrade-strategies integration for OKTIMAS (8190/550) — erp-suite.

Upstream : https://github.com/freqtrade/freqtrade-strategies
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | module_map | erp_ledger_plan | stock_plan | payroll_plan

What OKTIMAS does with it: freqtrade-strategies (freqtrade) — module map, ledger plan and stock budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8190, 'slug': 'freqtrade/freqtrade-strategies', 'name': 'freqtrade-strategies', 'license': 'GPL-3.0', 'domain': 'erp-suite', 'summary': 'freqtrade-strategies (freqtrade) — module map, ledger plan and stock budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_freqtrade_freqtrade_strategies_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def freqtrade_freqtrade_strategies_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def freqtrade_freqtrade_strategies_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def freqtrade_freqtrade_strategies_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def freqtrade_freqtrade_strategies_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_freqtrade_freqtrade_strategies_available",
    "freqtrade_freqtrade_strategies_get_info",
    "freqtrade_freqtrade_strategies_memory_add",
    "freqtrade_freqtrade_strategies_memory_search",
    "freqtrade_freqtrade_strategies_run",
]
