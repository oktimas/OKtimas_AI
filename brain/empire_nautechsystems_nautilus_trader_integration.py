"""nautilus_trader integration for OKTIMAS (7903/550) — trading-infra.

Upstream : https://github.com/nautechsystems/nautilus_trader
License  : LGPL-3.0
Tier     : native-offline
Ops      : demo | fix_plan | fix_check | fix_latency_budget

What OKTIMAS does with it: Nautilus_trader (nautechsystems) — FIX session plans, message checks and latency budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7903, 'slug': 'nautechsystems/nautilus_trader', 'name': 'nautilus_trader', 'license': 'LGPL-3.0', 'domain': 'trading-infra', 'summary': 'Nautilus_trader (nautechsystems) — FIX session plans, message checks and latency budgets.', 'link_status': 'metadata-only', 'license_verified': True, 'license_detail': 'LGPL-3.0 (metadata from LICENSE)'}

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


def is_nautechsystems_nautilus_trader_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def nautechsystems_nautilus_trader_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def nautechsystems_nautilus_trader_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def nautechsystems_nautilus_trader_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def nautechsystems_nautilus_trader_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_nautechsystems_nautilus_trader_available",
    "nautechsystems_nautilus_trader_get_info",
    "nautechsystems_nautilus_trader_memory_add",
    "nautechsystems_nautilus_trader_memory_search",
    "nautechsystems_nautilus_trader_run",
]
