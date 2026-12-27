"""Stop That Shit integration for OKTIMAS (2871/550) — agent-skills.

Upstream : https://github.com/lennney/stop-that-shit
License  : MIT
Tier     : native-offline
Ops      : demo | skill_plan | skill_manifest_check | skill_token_budget | skill_matrix

What OKTIMAS does with it: Multi-platform hook and skill guard that stops coding agents from scope creep and useless checksums.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2871, 'slug': 'lennney/stop-that-shit', 'name': 'Stop That Shit', 'license': 'MIT', 'domain': 'agent-skills', 'summary': 'Multi-platform hook and skill guard that stops coding agents from scope creep and useless checksums.', 'extra_ops': ['skill_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_lennney_stop_that_shit_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def lennney_stop_that_shit_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def lennney_stop_that_shit_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def lennney_stop_that_shit_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def lennney_stop_that_shit_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_lennney_stop_that_shit_available",
    "lennney_stop_that_shit_get_info",
    "lennney_stop_that_shit_memory_add",
    "lennney_stop_that_shit_memory_search",
    "lennney_stop_that_shit_run",
]
