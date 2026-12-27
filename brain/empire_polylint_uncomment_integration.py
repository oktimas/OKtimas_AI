"""Uncomment integration for OKTIMAS (7002/550) — agent-architecture.

Upstream : https://github.com/polylint/uncomment
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Fast, AST-accurate comment removal and tag-comment linting for 300+ languages, built on tree-sitter. CLI, GitHub Action, pre-commit hooks and agent plugins.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7002, 'slug': 'polylint/uncomment', 'name': 'Uncomment', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'Fast, AST-accurate comment removal and tag-comment linting for 300+ languages, built on tree-sitter. CLI, GitHub Action, pre-commit hooks and agent plugins.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_polylint_uncomment_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def polylint_uncomment_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def polylint_uncomment_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def polylint_uncomment_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def polylint_uncomment_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_polylint_uncomment_available",
    "polylint_uncomment_get_info",
    "polylint_uncomment_memory_add",
    "polylint_uncomment_memory_search",
    "polylint_uncomment_run",
]
