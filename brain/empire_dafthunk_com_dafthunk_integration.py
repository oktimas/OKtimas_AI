"""Dafthunk integration for OKTIMAS (6920/550) — agent-architecture.

Upstream : https://github.com/dafthunk-com/dafthunk
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: A workflow execution platform built on top of the fantastic Cloudflare infrastructure.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6920, 'slug': 'dafthunk-com/dafthunk', 'name': 'Dafthunk', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'A workflow execution platform built on top of the fantastic Cloudflare infrastructure.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_dafthunk_com_dafthunk_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def dafthunk_com_dafthunk_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def dafthunk_com_dafthunk_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def dafthunk_com_dafthunk_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def dafthunk_com_dafthunk_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_dafthunk_com_dafthunk_available",
    "dafthunk_com_dafthunk_get_info",
    "dafthunk_com_dafthunk_memory_add",
    "dafthunk_com_dafthunk_memory_search",
    "dafthunk_com_dafthunk_run",
]
