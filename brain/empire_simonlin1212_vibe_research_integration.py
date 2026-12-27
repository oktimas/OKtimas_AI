"""Vibe Research integration for OKTIMAS (2861/550) — quant-finance.

Upstream : https://github.com/simonlin1212/Vibe-Research
License  : MIT
Tier     : native-offline
Ops      : demo | analysis_plan | portfolio_opt | risk_metrics | factor_analysis | backtest_stats

What OKTIMAS does with it: Research workbench for China A-shares, US and HK stocks with data endpoints, backtests and reports.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2861, 'slug': 'simonlin1212/Vibe-Research', 'name': 'Vibe Research', 'license': 'MIT', 'domain': 'quant-finance', 'summary': 'Research workbench for China A-shares, US and HK stocks with data endpoints, backtests and reports.', 'extra_ops': ['analysis_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_simonlin1212_vibe_research_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def simonlin1212_vibe_research_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def simonlin1212_vibe_research_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def simonlin1212_vibe_research_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def simonlin1212_vibe_research_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_simonlin1212_vibe_research_available",
    "simonlin1212_vibe_research_get_info",
    "simonlin1212_vibe_research_memory_add",
    "simonlin1212_vibe_research_memory_search",
    "simonlin1212_vibe_research_run",
]
