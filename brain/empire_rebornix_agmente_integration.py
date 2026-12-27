"""Agmente integration for OKTIMAS (12069/550) — agent-architecture.

Upstream : https://github.com/rebornix/Agmente
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: iOS client for coding agents via ACP or Codex app-server.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 12069, 'slug': 'rebornix/Agmente', 'name': 'Agmente', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'iOS client for coding agents via ACP or Codex app-server.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_rebornix_agmente_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def rebornix_agmente_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def rebornix_agmente_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def rebornix_agmente_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def rebornix_agmente_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_rebornix_agmente_available",
    "rebornix_agmente_get_info",
    "rebornix_agmente_memory_add",
    "rebornix_agmente_memory_search",
    "rebornix_agmente_run",
]
