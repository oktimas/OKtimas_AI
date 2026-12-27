"""disruptor integration for OKTIMAS (3942/550) — trading-infra.

Upstream : https://github.com/LMAX-Exchange/disruptor
License  : unverified
Tier     : native-offline
Ops      : demo | fix_plan | fix_check | fix_latency_budget

What OKTIMAS does with it: Disruptor (LMAX-Exchange) — FIX session plans, message checks and latency budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3942, 'slug': 'LMAX-Exchange/disruptor', 'name': 'disruptor', 'license': 'unverified', 'domain': 'trading-infra', 'summary': 'Disruptor (LMAX-Exchange) — FIX session plans, message checks and latency budgets.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_lmax_exchange_disruptor_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def lmax_exchange_disruptor_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def lmax_exchange_disruptor_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def lmax_exchange_disruptor_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def lmax_exchange_disruptor_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_lmax_exchange_disruptor_available",
    "lmax_exchange_disruptor_get_info",
    "lmax_exchange_disruptor_memory_add",
    "lmax_exchange_disruptor_memory_search",
    "lmax_exchange_disruptor_run",
]
