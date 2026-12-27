"""isomorphic-git integration for OKTIMAS (794/550) — vcs-release.

Upstream : https://github.com/isomorphic-git/isomorphic-git
License  : MIT
Tier     : native-offline
Ops      : demo | commit_plan | changelog | semver_bump | pr_review | release_plan | history_plan | update_plan

What OKTIMAS does with it: Pure JavaScript git implementation for Node and browsers.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 794, 'slug': 'isomorphic-git/isomorphic-git', 'name': 'isomorphic-git', 'license': 'MIT', 'domain': 'vcs-release', 'summary': 'Pure JavaScript git implementation for Node and browsers.', 'extra_ops': ['commit_plan'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE.md)'}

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


def is_isomorphic_git_isomorphic_git_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def isomorphic_git_isomorphic_git_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def isomorphic_git_isomorphic_git_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def isomorphic_git_isomorphic_git_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def isomorphic_git_isomorphic_git_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_isomorphic_git_isomorphic_git_available",
    "isomorphic_git_isomorphic_git_get_info",
    "isomorphic_git_isomorphic_git_memory_add",
    "isomorphic_git_isomorphic_git_memory_search",
    "isomorphic_git_isomorphic_git_run",
]
