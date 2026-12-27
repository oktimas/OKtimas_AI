"""OpenInstinct integration for OKTIMAS (12302/550) — prompt-optimization.

Upstream : https://github.com/Merit-Systems/OpenInstinct
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: iMessage personal assistant + password vault.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 12302, 'slug': 'Merit-Systems/OpenInstinct', 'name': 'OpenInstinct', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'iMessage personal assistant + password vault.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_merit_systems_openinstinct_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def merit_systems_openinstinct_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def merit_systems_openinstinct_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def merit_systems_openinstinct_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def merit_systems_openinstinct_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_merit_systems_openinstinct_available",
    "merit_systems_openinstinct_get_info",
    "merit_systems_openinstinct_memory_add",
    "merit_systems_openinstinct_memory_search",
    "merit_systems_openinstinct_run",
]
