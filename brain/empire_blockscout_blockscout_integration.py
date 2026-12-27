"""Blockscout integration for OKTIMAS (1358/550) — chain-platform.

Upstream : https://github.com/blockscout/blockscout
License  : unverified
Tier     : native-offline
Ops      : demo | explorer_plan | indexer_plan | oracle_plan | storage_chain_plan

What OKTIMAS does with it: Open-source block explorer for EVM chains.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1358, 'slug': 'blockscout/blockscout', 'name': 'Blockscout', 'license': 'unverified', 'domain': 'chain-platform', 'summary': 'Open-source block explorer for EVM chains.', 'extra_ops': ['explorer_plan', 'indexer_plan'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_blockscout_blockscout_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def blockscout_blockscout_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def blockscout_blockscout_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def blockscout_blockscout_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def blockscout_blockscout_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_blockscout_blockscout_available",
    "blockscout_blockscout_get_info",
    "blockscout_blockscout_memory_add",
    "blockscout_blockscout_memory_search",
    "blockscout_blockscout_run",
]
