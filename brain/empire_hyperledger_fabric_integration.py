"""Hyperledger Fabric integration for OKTIMAS (1353/550) — chain-platform.

Upstream : https://github.com/hyperledger/fabric
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | indexer_plan | node_health_plan | explorer_plan | oracle_plan | storage_chain_plan

What OKTIMAS does with it: Permissioned enterprise blockchain with channels and chaincode.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1353, 'slug': 'hyperledger/fabric', 'name': 'Hyperledger Fabric', 'license': 'Apache-2.0', 'domain': 'chain-platform', 'summary': 'Permissioned enterprise blockchain with channels and chaincode.', 'extra_ops': ['indexer_plan', 'node_health_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_hyperledger_fabric_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def hyperledger_fabric_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def hyperledger_fabric_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def hyperledger_fabric_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def hyperledger_fabric_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_hyperledger_fabric_available",
    "hyperledger_fabric_get_info",
    "hyperledger_fabric_memory_add",
    "hyperledger_fabric_memory_search",
    "hyperledger_fabric_run",
]
