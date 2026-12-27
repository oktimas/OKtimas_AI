"""Exxperts integration for OKTIMAS (12328/550) — memory.

Upstream : https://github.com/EXXETA/exxperts
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: A free, open-source AI workspace for your desktop. Each project gets its own room that learns as you chat. Bring your files, connect your tools, automate tasks and switch AI models without starting over.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 12328, 'slug': 'EXXETA/exxperts', 'name': 'Exxperts', 'license': 'Apache-2.0', 'domain': 'memory', 'summary': 'A free, open-source AI workspace for your desktop. Each project gets its own room that learns as you chat. Bring your files, connect your tools, automate tasks and switch AI models without starting over.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_exxeta_exxperts_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def exxeta_exxperts_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def exxeta_exxperts_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def exxeta_exxperts_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def exxeta_exxperts_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_exxeta_exxperts_available",
    "exxeta_exxperts_get_info",
    "exxeta_exxperts_memory_add",
    "exxeta_exxperts_memory_search",
    "exxeta_exxperts_run",
]
