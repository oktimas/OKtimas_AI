"""OpenBiliClaw integration for OKTIMAS (2959/550) — recommender-systems.

Upstream : https://github.com/whiteguo233/OpenBiliClaw
License  : MIT
Tier     : native-offline
Ops      : demo | action_plan | rec_plan | rec_quality_check | rec_serving_budget | rec_feature_matrix

What OKTIMAS does with it: Personal content recommendation agent that finds worthwhile content across 14 platforms.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2959, 'slug': 'whiteguo233/OpenBiliClaw', 'name': 'OpenBiliClaw', 'license': 'MIT', 'domain': 'recommender-systems', 'summary': 'Personal content recommendation agent that finds worthwhile content across 14 platforms.', 'extra_ops': ['action_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_whiteguo233_openbiliclaw_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def whiteguo233_openbiliclaw_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def whiteguo233_openbiliclaw_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def whiteguo233_openbiliclaw_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def whiteguo233_openbiliclaw_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_whiteguo233_openbiliclaw_available",
    "whiteguo233_openbiliclaw_get_info",
    "whiteguo233_openbiliclaw_memory_add",
    "whiteguo233_openbiliclaw_memory_search",
    "whiteguo233_openbiliclaw_run",
]
