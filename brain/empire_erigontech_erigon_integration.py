"""erigon integration for OKTIMAS (5626/550) — chain-client.

Upstream : https://github.com/erigontech/erigon
License  : LGPL-3.0
Tier     : native-offline
Ops      : demo | chain_tx_plan | wallet_plan | abi_call_plan | chain_risk_check

What OKTIMAS does with it: Erigon (erigontech) — node/tx planning, wallet and ABI call plans with risk checks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5626, 'slug': 'erigontech/erigon', 'name': 'erigon', 'license': 'LGPL-3.0', 'domain': 'chain-client', 'summary': 'Erigon (erigontech) — node/tx planning, wallet and ABI call plans with risk checks.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'LGPL-3.0 (read from COPYING)'}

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


def is_erigontech_erigon_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def erigontech_erigon_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def erigontech_erigon_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def erigontech_erigon_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def erigontech_erigon_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_erigontech_erigon_available",
    "erigontech_erigon_get_info",
    "erigontech_erigon_memory_add",
    "erigontech_erigon_memory_search",
    "erigontech_erigon_run",
]
