"""Reticle integration for OKTIMAS (3509/550) — benchmark.

Upstream : https://github.com/reticlehq/reticle
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | grade | report | needle | normalize

What OKTIMAS does with it: Proof for what your AI agent does. Reticle drives the real app, in the browser or on the desktop, and returns pass, fail or cannot tell, with the evidence.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3509, 'slug': 'reticlehq/reticle', 'name': 'Reticle', 'license': 'Apache-2.0', 'domain': 'benchmark', 'summary': 'Proof for what your AI agent does. Reticle drives the real app, in the browser or on the desktop, and returns pass, fail or cannot tell, with the evidence.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_reticlehq_reticle_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def reticlehq_reticle_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def reticlehq_reticle_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def reticlehq_reticle_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def reticlehq_reticle_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_reticlehq_reticle_available",
    "reticlehq_reticle_get_info",
    "reticlehq_reticle_memory_add",
    "reticlehq_reticle_memory_search",
    "reticlehq_reticle_run",
]
