"""Archipelago integration for OKTIMAS (10115/550) — rl-environment.

Upstream : https://github.com/Mercor-Intelligence/archipelago
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: Harness for running and evaluating AI agents against RL environments.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10115, 'slug': 'Mercor-Intelligence/archipelago', 'name': 'Archipelago', 'license': 'Apache-2.0', 'domain': 'rl-environment', 'summary': 'Harness for running and evaluating AI agents against RL environments.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_mercor_intelligence_archipelago_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mercor_intelligence_archipelago_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mercor_intelligence_archipelago_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mercor_intelligence_archipelago_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mercor_intelligence_archipelago_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mercor_intelligence_archipelago_available",
    "mercor_intelligence_archipelago_get_info",
    "mercor_intelligence_archipelago_memory_add",
    "mercor_intelligence_archipelago_memory_search",
    "mercor_intelligence_archipelago_run",
]
