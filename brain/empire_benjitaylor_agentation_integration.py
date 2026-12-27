"""Agentation integration for OKTIMAS (2649/550) — ui-visual.

Upstream : https://github.com/benjitaylor/agentation
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | visual_plan | snapshot_policy | visual_diff_check

What OKTIMAS does with it: Visual feedback tool for agents: point at UI elements to report issues.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2649, 'slug': 'benjitaylor/agentation', 'name': 'Agentation', 'license': 'NOASSERTION', 'domain': 'ui-visual', 'summary': 'Visual feedback tool for agents: point at UI elements to report issues.', 'extra_ops': ['visual_plan'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_benjitaylor_agentation_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def benjitaylor_agentation_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def benjitaylor_agentation_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def benjitaylor_agentation_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def benjitaylor_agentation_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_benjitaylor_agentation_available",
    "benjitaylor_agentation_get_info",
    "benjitaylor_agentation_memory_add",
    "benjitaylor_agentation_memory_search",
    "benjitaylor_agentation_run",
]
