"""Anchor integration for OKTIMAS (1333/550) — chain-client.

Upstream : https://github.com/coral-xyz/anchor
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | abi_call_plan | chain_tx_plan | wallet_plan | chain_risk_check

What OKTIMAS does with it: Solana program framework with an IDL and typed client generation.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1333, 'slug': 'coral-xyz/anchor', 'name': 'Anchor', 'license': 'Apache-2.0', 'domain': 'chain-client', 'summary': 'Solana program framework with an IDL and typed client generation.', 'extra_ops': ['abi_call_plan', 'chain_tx_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_coral_xyz_anchor_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def coral_xyz_anchor_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def coral_xyz_anchor_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def coral_xyz_anchor_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def coral_xyz_anchor_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_coral_xyz_anchor_available",
    "coral_xyz_anchor_get_info",
    "coral_xyz_anchor_memory_add",
    "coral_xyz_anchor_memory_search",
    "coral_xyz_anchor_run",
]
