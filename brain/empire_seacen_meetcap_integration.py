"""Meetcap integration for OKTIMAS (9619/550) — long-context.

Upstream : https://github.com/seacen/meetcap
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | long_context_probe | chunk | compress

What OKTIMAS does with it: Powerful, free, context-aware AI native meeting assistant that transcribes in real-time and locally on your computer, writes the minutes, and lets your AI agent drive it.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9619, 'slug': 'seacen/meetcap', 'name': 'Meetcap', 'license': 'NOASSERTION', 'domain': 'long-context', 'summary': 'Powerful, free, context-aware AI native meeting assistant that transcribes in real-time and locally on your computer, writes the minutes, and lets your AI agent drive it.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_seacen_meetcap_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def seacen_meetcap_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def seacen_meetcap_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def seacen_meetcap_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def seacen_meetcap_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_seacen_meetcap_available",
    "seacen_meetcap_get_info",
    "seacen_meetcap_memory_add",
    "seacen_meetcap_memory_search",
    "seacen_meetcap_run",
]
