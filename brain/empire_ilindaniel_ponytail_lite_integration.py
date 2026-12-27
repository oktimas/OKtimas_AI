"""Ponytail Lite integration for OKTIMAS (9783/550) — prompt-optimization.

Upstream : https://github.com/ilindaniel/ponytail-lite
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Stop agents from over-engineering. Inspired by Ponytail, but without the plugin madness. Just one AGENTS.md file.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9783, 'slug': 'ilindaniel/ponytail-lite', 'name': 'Ponytail Lite', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'Stop agents from over-engineering. Inspired by Ponytail, but without the plugin madness. Just one AGENTS.md file.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_ilindaniel_ponytail_lite_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ilindaniel_ponytail_lite_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ilindaniel_ponytail_lite_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ilindaniel_ponytail_lite_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ilindaniel_ponytail_lite_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ilindaniel_ponytail_lite_available",
    "ilindaniel_ponytail_lite_get_info",
    "ilindaniel_ponytail_lite_memory_add",
    "ilindaniel_ponytail_lite_memory_search",
    "ilindaniel_ponytail_lite_run",
]
