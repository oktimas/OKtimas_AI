"""Changesets integration for OKTIMAS (804/550) — vcs-release.

Upstream : https://github.com/changesets/changesets
License  : MIT
Tier     : native-offline
Ops      : demo | semver_bump | changelog | commit_plan | pr_review | release_plan | history_plan | update_plan

What OKTIMAS does with it: Monorepo release workflow with human-written change notes.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 804, 'slug': 'changesets/changesets', 'name': 'Changesets', 'license': 'MIT', 'domain': 'vcs-release', 'summary': 'Monorepo release workflow with human-written change notes.', 'extra_ops': ['semver_bump', 'changelog'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_changesets_changesets_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def changesets_changesets_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def changesets_changesets_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def changesets_changesets_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def changesets_changesets_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_changesets_changesets_available",
    "changesets_changesets_get_info",
    "changesets_changesets_memory_add",
    "changesets_changesets_memory_search",
    "changesets_changesets_run",
]
