"""Notsoserial integration for OKTIMAS (6199/550) — agent-architecture.

Upstream : https://github.com/kantega/notsoserial
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Java Agent which mitigates deserialisation attacks by making certain classes unserializable.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6199, 'slug': 'kantega/notsoserial', 'name': 'Notsoserial', 'license': 'Apache-2.0', 'domain': 'agent-architecture', 'summary': 'Java Agent which mitigates deserialisation attacks by making certain classes unserializable.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_kantega_notsoserial_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def kantega_notsoserial_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def kantega_notsoserial_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def kantega_notsoserial_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def kantega_notsoserial_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_kantega_notsoserial_available",
    "kantega_notsoserial_get_info",
    "kantega_notsoserial_memory_add",
    "kantega_notsoserial_memory_search",
    "kantega_notsoserial_run",
]
