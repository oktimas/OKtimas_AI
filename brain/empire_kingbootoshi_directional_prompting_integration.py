"""Directional Prompting integration for OKTIMAS (6294/550) — prompt-optimization.

Upstream : https://github.com/kingbootoshi/directional-prompting
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Outcome-first plus directional language. A two-layer skill for writing prompts, agent directives, and skill descriptions. Works in Claude Code and Codex CLI.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6294, 'slug': 'kingbootoshi/directional-prompting', 'name': 'Directional Prompting', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'Outcome-first plus directional language. A two-layer skill for writing prompts, agent directives, and skill descriptions. Works in Claude Code and Codex CLI.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_kingbootoshi_directional_prompting_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def kingbootoshi_directional_prompting_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def kingbootoshi_directional_prompting_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def kingbootoshi_directional_prompting_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def kingbootoshi_directional_prompting_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_kingbootoshi_directional_prompting_available",
    "kingbootoshi_directional_prompting_get_info",
    "kingbootoshi_directional_prompting_memory_add",
    "kingbootoshi_directional_prompting_memory_search",
    "kingbootoshi_directional_prompting_run",
]
