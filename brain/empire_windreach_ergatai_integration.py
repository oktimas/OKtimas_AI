"""Ergatai integration for OKTIMAS (5918/550) — agent-society.

Upstream : https://github.com/windreach/ergatai
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | plan | score | vote | episode_stats

What OKTIMAS does with it: A lightweight, elegant desktop app for centralized management of Agents.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5918, 'slug': 'windreach/ergatai', 'name': 'Ergatai', 'license': 'Apache-2.0', 'domain': 'agent-society', 'summary': 'A lightweight, elegant desktop app for centralized management of Agents.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_windreach_ergatai_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def windreach_ergatai_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def windreach_ergatai_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def windreach_ergatai_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def windreach_ergatai_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_windreach_ergatai_available",
    "windreach_ergatai_get_info",
    "windreach_ergatai_memory_add",
    "windreach_ergatai_memory_search",
    "windreach_ergatai_run",
]
