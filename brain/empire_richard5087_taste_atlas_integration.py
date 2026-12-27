"""Taste Atlas integration for OKTIMAS (6246/550) — prompt-optimization.

Upstream : https://github.com/Richard5087/taste-atlas
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: An atlas of human beauty, craft, and timeless ideas across 7 pillars, 21 domains, and 81 motifs — connected by reasoned cross-domain bridges.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6246, 'slug': 'Richard5087/taste-atlas', 'name': 'Taste Atlas', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'An atlas of human beauty, craft, and timeless ideas across 7 pillars, 21 domains, and 81 motifs — connected by reasoned cross-domain bridges.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_richard5087_taste_atlas_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def richard5087_taste_atlas_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def richard5087_taste_atlas_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def richard5087_taste_atlas_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def richard5087_taste_atlas_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_richard5087_taste_atlas_available",
    "richard5087_taste_atlas_get_info",
    "richard5087_taste_atlas_memory_add",
    "richard5087_taste_atlas_memory_search",
    "richard5087_taste_atlas_run",
]
