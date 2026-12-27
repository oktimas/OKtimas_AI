"""jesse integration for OKTIMAS (5600/550) — trading-infra.

Upstream : https://github.com/jesse-ai/jesse
License  : MIT
Tier     : native-offline
Ops      : demo | fix_plan | fix_check | fix_latency_budget

What OKTIMAS does with it: Jesse (jesse-ai) — market-data/exchange planning, backtest statistics and risk budgets (paper only).

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5600, 'slug': 'jesse-ai/jesse', 'name': 'jesse', 'license': 'MIT', 'domain': 'trading-infra', 'summary': 'Jesse (jesse-ai) — market-data/exchange planning, backtest statistics and risk budgets (paper only).', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_jesse_ai_jesse_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jesse_ai_jesse_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jesse_ai_jesse_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jesse_ai_jesse_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jesse_ai_jesse_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jesse_ai_jesse_available",
    "jesse_ai_jesse_get_info",
    "jesse_ai_jesse_memory_add",
    "jesse_ai_jesse_memory_search",
    "jesse_ai_jesse_run",
]
