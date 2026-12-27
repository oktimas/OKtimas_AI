"""Diel Cloud integration for OKTIMAS (3816/550) — prompt-optimization.

Upstream : https://github.com/aeonfun/diel-cloud
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: AI agents that ship PRs, find bugs and write your reports, 24/7.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3816, 'slug': 'aeonfun/diel-cloud', 'name': 'Diel Cloud', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'AI agents that ship PRs, find bugs and write your reports, 24/7.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_aeonfun_diel_cloud_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def aeonfun_diel_cloud_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def aeonfun_diel_cloud_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def aeonfun_diel_cloud_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def aeonfun_diel_cloud_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_aeonfun_diel_cloud_available",
    "aeonfun_diel_cloud_get_info",
    "aeonfun_diel_cloud_memory_add",
    "aeonfun_diel_cloud_memory_search",
    "aeonfun_diel_cloud_run",
]
