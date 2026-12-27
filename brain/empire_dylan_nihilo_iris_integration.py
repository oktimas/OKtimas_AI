"""Iris integration for OKTIMAS (5785/550) — agent-architecture.

Upstream : https://github.com/Dylan-Nihilo/iris
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Screen recordings that zoom on what matters, for people and for AI agents. A macOS CLI with automatic zoom, smooth pointer, captions; works with Playwright, CDP and computer use.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5785, 'slug': 'Dylan-Nihilo/iris', 'name': 'Iris', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'Screen recordings that zoom on what matters, for people and for AI agents. A macOS CLI with automatic zoom, smooth pointer, captions; works with Playwright, CDP and computer use.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_dylan_nihilo_iris_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def dylan_nihilo_iris_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def dylan_nihilo_iris_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def dylan_nihilo_iris_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def dylan_nihilo_iris_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_dylan_nihilo_iris_available",
    "dylan_nihilo_iris_get_info",
    "dylan_nihilo_iris_memory_add",
    "dylan_nihilo_iris_memory_search",
    "dylan_nihilo_iris_run",
]
