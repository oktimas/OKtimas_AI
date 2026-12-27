"""Hardhat integration for OKTIMAS (1323/550) — smart-contract.

Upstream : https://github.com/NomicFoundation/hardhat
License  : unverified
Tier     : native-offline
Ops      : demo | contract_audit | tx_plan | gas_plan | contract_risk_review

What OKTIMAS does with it: Ethereum development environment with a local chain and plugins.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1323, 'slug': 'NomicFoundation/hardhat', 'name': 'Hardhat', 'license': 'unverified', 'domain': 'smart-contract', 'summary': 'Ethereum development environment with a local chain and plugins.', 'extra_ops': ['contract_audit', 'tx_plan'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_nomicfoundation_hardhat_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def nomicfoundation_hardhat_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def nomicfoundation_hardhat_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def nomicfoundation_hardhat_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def nomicfoundation_hardhat_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_nomicfoundation_hardhat_available",
    "nomicfoundation_hardhat_get_info",
    "nomicfoundation_hardhat_memory_add",
    "nomicfoundation_hardhat_memory_search",
    "nomicfoundation_hardhat_run",
]
