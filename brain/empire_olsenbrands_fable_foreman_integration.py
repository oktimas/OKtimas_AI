"""Fable Foreman integration for OKTIMAS (6853/550) — prompt-optimization.

Upstream : https://github.com/olsenbrands/fable-foreman
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Turn Fable or Opus into your agent orchestrator: plan coding work, assign capable Claude, Codex, or Grok agents, and personally verify the result.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6853, 'slug': 'olsenbrands/fable-foreman', 'name': 'Fable Foreman', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'Turn Fable or Opus into your agent orchestrator: plan coding work, assign capable Claude, Codex, or Grok agents, and personally verify the result.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_olsenbrands_fable_foreman_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def olsenbrands_fable_foreman_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def olsenbrands_fable_foreman_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def olsenbrands_fable_foreman_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def olsenbrands_fable_foreman_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_olsenbrands_fable_foreman_available",
    "olsenbrands_fable_foreman_get_info",
    "olsenbrands_fable_foreman_memory_add",
    "olsenbrands_fable_foreman_memory_search",
    "olsenbrands_fable_foreman_run",
]
