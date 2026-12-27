"""Books For Bots integration for OKTIMAS (6062/550) — agent-architecture.

Upstream : https://github.com/prime-radiant-inc/books-for-bots
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Rust CLI that converts EPUBs into a single YAML-headed Markdown file with per-chapter byte and line offsets, giving LLM agents a navigation API for token-efficient reading.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6062, 'slug': 'prime-radiant-inc/books-for-bots', 'name': 'Books For Bots', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'Rust CLI that converts EPUBs into a single YAML-headed Markdown file with per-chapter byte and line offsets, giving LLM agents a navigation API for token-efficient reading.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_prime_radiant_inc_books_for_bots_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def prime_radiant_inc_books_for_bots_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def prime_radiant_inc_books_for_bots_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def prime_radiant_inc_books_for_bots_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def prime_radiant_inc_books_for_bots_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_prime_radiant_inc_books_for_bots_available",
    "prime_radiant_inc_books_for_bots_get_info",
    "prime_radiant_inc_books_for_bots_memory_add",
    "prime_radiant_inc_books_for_bots_memory_search",
    "prime_radiant_inc_books_for_bots_run",
]
