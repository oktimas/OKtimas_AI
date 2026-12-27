"""Awesome Robots Icl integration for OKTIMAS (4557/550) — rl-environment.

Upstream : https://github.com/JethroJames/awesome-robots-icl
License  : MIT
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: Companion to “In-Context Learning for Robots: Foundations, Agentic Systems, and Self-Improvement” — survey and literature on contextual adaptation, agentic robotics, and reusable knowledge.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4557, 'slug': 'JethroJames/awesome-robots-icl', 'name': 'Awesome Robots Icl', 'license': 'MIT', 'domain': 'rl-environment', 'summary': 'Companion to “In-Context Learning for Robots: Foundations, Agentic Systems, and Self-Improvement” — survey and literature on contextual adaptation, agentic robotics, and reusable knowledge.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_jethrojames_awesome_robots_icl_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jethrojames_awesome_robots_icl_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jethrojames_awesome_robots_icl_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jethrojames_awesome_robots_icl_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jethrojames_awesome_robots_icl_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jethrojames_awesome_robots_icl_available",
    "jethrojames_awesome_robots_icl_get_info",
    "jethrojames_awesome_robots_icl_memory_add",
    "jethrojames_awesome_robots_icl_memory_search",
    "jethrojames_awesome_robots_icl_run",
]
