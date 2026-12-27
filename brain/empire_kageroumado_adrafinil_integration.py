"""Adrafinil integration for OKTIMAS (12144/550) — agent-architecture.

Upstream : https://github.com/kageroumado/adrafinil
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Keep your Mac awake only while AI coding agents are working.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 12144, 'slug': 'kageroumado/adrafinil', 'name': 'Adrafinil', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'Keep your Mac awake only while AI coding agents are working.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_kageroumado_adrafinil_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def kageroumado_adrafinil_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def kageroumado_adrafinil_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def kageroumado_adrafinil_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def kageroumado_adrafinil_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_kageroumado_adrafinil_available",
    "kageroumado_adrafinil_get_info",
    "kageroumado_adrafinil_memory_add",
    "kageroumado_adrafinil_memory_search",
    "kageroumado_adrafinil_run",
]
