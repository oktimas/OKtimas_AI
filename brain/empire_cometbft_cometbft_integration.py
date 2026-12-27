"""CometBFT integration for OKTIMAS (1359/550) — chain-platform.

Upstream : https://github.com/cometbft/cometbft
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | node_health_plan | oracle_plan | indexer_plan | explorer_plan | storage_chain_plan

What OKTIMAS does with it: Byzantine-fault-tolerant consensus engine behind Cosmos chains.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1359, 'slug': 'cometbft/cometbft', 'name': 'CometBFT', 'license': 'Apache-2.0', 'domain': 'chain-platform', 'summary': 'Byzantine-fault-tolerant consensus engine behind Cosmos chains.', 'extra_ops': ['node_health_plan', 'oracle_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_cometbft_cometbft_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def cometbft_cometbft_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def cometbft_cometbft_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def cometbft_cometbft_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def cometbft_cometbft_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_cometbft_cometbft_available",
    "cometbft_cometbft_get_info",
    "cometbft_cometbft_memory_add",
    "cometbft_cometbft_memory_search",
    "cometbft_cometbft_run",
]
