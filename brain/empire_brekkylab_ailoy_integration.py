"""Ailoy integration for OKTIMAS (10139/550) — agent-architecture.

Upstream : https://github.com/brekkylab/ailoy
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Open-source, model-agnostic agent SDK for Python, Node.js and Rust with the sandbox built in: every agent gets its own Linux microVM, on your machine, with no Docker. An alternative to the Claude Agent SDK and the OpenAI Agents SDK. Runs…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10139, 'slug': 'brekkylab/ailoy', 'name': 'Ailoy', 'license': 'Apache-2.0', 'domain': 'agent-architecture', 'summary': 'Open-source, model-agnostic agent SDK for Python, Node.js and Rust with the sandbox built in: every agent gets its own Linux microVM, on your machine, with no Docker. An alternative to the Claude Agent SDK and the OpenAI Agents SDK. Runs…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_brekkylab_ailoy_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def brekkylab_ailoy_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def brekkylab_ailoy_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def brekkylab_ailoy_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def brekkylab_ailoy_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_brekkylab_ailoy_available",
    "brekkylab_ailoy_get_info",
    "brekkylab_ailoy_memory_add",
    "brekkylab_ailoy_memory_search",
    "brekkylab_ailoy_run",
]
