"""Ravenseat integration for OKTIMAS (5867/550) — planning.

Upstream : https://github.com/vegardjorg/ravenseat
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | config_review

What OKTIMAS does with it: Engineering discipline for Claude Code agents. Ravenseat provides a persistent coordination layer for Claude Code that coordinates parallel agents in separate Git worktrees, verifies their commits with your own checks, and merges passing…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5867, 'slug': 'vegardjorg/ravenseat', 'name': 'Ravenseat', 'license': 'MIT', 'domain': 'planning', 'summary': 'Engineering discipline for Claude Code agents. Ravenseat provides a persistent coordination layer for Claude Code that coordinates parallel agents in separate Git worktrees, verifies their commits with your own checks, and merges passing…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_vegardjorg_ravenseat_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def vegardjorg_ravenseat_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def vegardjorg_ravenseat_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def vegardjorg_ravenseat_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def vegardjorg_ravenseat_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_vegardjorg_ravenseat_available",
    "vegardjorg_ravenseat_get_info",
    "vegardjorg_ravenseat_memory_add",
    "vegardjorg_ravenseat_memory_search",
    "vegardjorg_ravenseat_run",
]
