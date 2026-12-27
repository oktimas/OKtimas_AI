"""Outsourcerer integration for OKTIMAS (4579/550) — prompt-optimization.

Upstream : https://github.com/alexgreensh/outsourcerer
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Make your AI agents work as a team. Keep working in 1 session while it orchestrates swarms of models via your other subs, harnesses & local models. Built-in Factory: long plans, proven steps, safe merges. Carries your setup, tracks every…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4579, 'slug': 'alexgreensh/outsourcerer', 'name': 'Outsourcerer', 'license': 'NOASSERTION', 'domain': 'prompt-optimization', 'summary': 'Make your AI agents work as a team. Keep working in 1 session while it orchestrates swarms of models via your other subs, harnesses & local models. Built-in Factory: long plans, proven steps, safe merges. Carries your setup, tracks every…', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_alexgreensh_outsourcerer_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def alexgreensh_outsourcerer_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def alexgreensh_outsourcerer_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def alexgreensh_outsourcerer_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def alexgreensh_outsourcerer_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_alexgreensh_outsourcerer_available",
    "alexgreensh_outsourcerer_get_info",
    "alexgreensh_outsourcerer_memory_add",
    "alexgreensh_outsourcerer_memory_search",
    "alexgreensh_outsourcerer_run",
]
