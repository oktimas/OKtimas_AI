"""Drawn By Code integration for OKTIMAS (5967/550) — prompt-optimization.

Upstream : https://github.com/illodev/drawn-by-code
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: An open animation lab where JavaScript draws every frame. We work mainly with Claude and GPT. Use any AI coding assistant to make a film or contribute a style.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5967, 'slug': 'illodev/drawn-by-code', 'name': 'Drawn By Code', 'license': 'NOASSERTION', 'domain': 'prompt-optimization', 'summary': 'An open animation lab where JavaScript draws every frame. We work mainly with Claude and GPT. Use any AI coding assistant to make a film or contribute a style.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_illodev_drawn_by_code_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def illodev_drawn_by_code_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def illodev_drawn_by_code_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def illodev_drawn_by_code_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def illodev_drawn_by_code_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_illodev_drawn_by_code_available",
    "illodev_drawn_by_code_get_info",
    "illodev_drawn_by_code_memory_add",
    "illodev_drawn_by_code_memory_search",
    "illodev_drawn_by_code_run",
]
