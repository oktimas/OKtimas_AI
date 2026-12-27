"""The Hive integration for OKTIMAS (6883/550) — agent-society.

Upstream : https://github.com/ask-the-hive/the-hive
License  : unverified
Tier     : native-offline
Ops      : demo | plan | score | vote | episode_stats

What OKTIMAS does with it: Multi-agent DeFi swarm for Solana research and execution.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6883, 'slug': 'ask-the-hive/the-hive', 'name': 'The Hive', 'license': 'unverified', 'domain': 'agent-society', 'summary': 'Multi-agent DeFi swarm for Solana research and execution.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_ask_the_hive_the_hive_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ask_the_hive_the_hive_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ask_the_hive_the_hive_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ask_the_hive_the_hive_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ask_the_hive_the_hive_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ask_the_hive_the_hive_available",
    "ask_the_hive_the_hive_get_info",
    "ask_the_hive_the_hive_memory_add",
    "ask_the_hive_the_hive_memory_search",
    "ask_the_hive_the_hive_run",
]
