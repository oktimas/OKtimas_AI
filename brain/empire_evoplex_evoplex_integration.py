"""Evoplex integration for OKTIMAS (6281/550) — rl-environment.

Upstream : https://github.com/evoplex/evoplex
License  : unverified
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: Evoplex is a fast, robust and extensible platform for developing agent-based models and multi-agent systems on networks. It's available for Windows, Linux and macOS.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6281, 'slug': 'evoplex/evoplex', 'name': 'Evoplex', 'license': 'unverified', 'domain': 'rl-environment', 'summary': "Evoplex is a fast, robust and extensible platform for developing agent-based models and multi-agent systems on networks. It's available for Windows, Linux and macOS.", 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_evoplex_evoplex_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def evoplex_evoplex_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def evoplex_evoplex_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def evoplex_evoplex_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def evoplex_evoplex_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_evoplex_evoplex_available",
    "evoplex_evoplex_get_info",
    "evoplex_evoplex_memory_add",
    "evoplex_evoplex_memory_search",
    "evoplex_evoplex_run",
]
