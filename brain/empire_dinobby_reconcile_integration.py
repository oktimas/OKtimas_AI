"""ReConcile integration for OKTIMAS (32/550) — agent-architecture.

Upstream : https://github.com/dinobby/ReConcile
License  : MIT
Tier     : native-offline
Ops      : demo | vote | debate | plan | score | reflect | compress

What OKTIMAS does with it: confidence-weighted multi-agent reconciliation; OKTIMAS gets weighted voting.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 32, 'slug': 'dinobby/ReConcile', 'name': 'ReConcile', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'confidence-weighted multi-agent reconciliation; OKTIMAS gets weighted voting.', 'extra_ops': ['vote', 'debate'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_dinobby_reconcile_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def dinobby_reconcile_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def dinobby_reconcile_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def dinobby_reconcile_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def dinobby_reconcile_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_dinobby_reconcile_available",
    "dinobby_reconcile_get_info",
    "dinobby_reconcile_memory_add",
    "dinobby_reconcile_memory_search",
    "dinobby_reconcile_run",
]
