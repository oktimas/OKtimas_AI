"""Community Resources integration for OKTIMAS (3594/550) — prompt-optimization.

Upstream : https://github.com/figma/community-resources
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: A collection of open source plugins, widgets, agent skills, and developer resources for Figma products that have been shared on GitHub.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3594, 'slug': 'figma/community-resources', 'name': 'Community Resources', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'A collection of open source plugins, widgets, agent skills, and developer resources for Figma products that have been shared on GitHub.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_figma_community_resources_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def figma_community_resources_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def figma_community_resources_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def figma_community_resources_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def figma_community_resources_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_figma_community_resources_available",
    "figma_community_resources_get_info",
    "figma_community_resources_memory_add",
    "figma_community_resources_memory_search",
    "figma_community_resources_run",
]
