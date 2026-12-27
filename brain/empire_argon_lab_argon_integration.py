"""Argon integration for OKTIMAS (6406/550) — agent-architecture.

Upstream : https://github.com/argon-lab/argon
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: MongoDB sandboxes for AI agents: give every agent run its own real database forked from your data (your own replica set, or a MongoDB Atlas source, free M0 included), then review, merge or discard what it changed. Git for MongoDB…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6406, 'slug': 'argon-lab/argon', 'name': 'Argon', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'MongoDB sandboxes for AI agents: give every agent run its own real database forked from your data (your own replica set, or a MongoDB Atlas source, free M0 included), then review, merge or discard what it changed. Git for MongoDB…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_argon_lab_argon_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def argon_lab_argon_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def argon_lab_argon_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def argon_lab_argon_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def argon_lab_argon_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_argon_lab_argon_available",
    "argon_lab_argon_get_info",
    "argon_lab_argon_memory_add",
    "argon_lab_argon_memory_search",
    "argon_lab_argon_run",
]
