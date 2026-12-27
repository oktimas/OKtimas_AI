"""Git Worktree Demo integration for OKTIMAS (5874/550) — prompt-optimization.

Upstream : https://github.com/deancourse/git-worktree-demo
License  : unverified
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 一站式業務管理平台，助你掌控銷售線、提升成交率。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5874, 'slug': 'deancourse/git-worktree-demo', 'name': 'Git Worktree Demo', 'license': 'unverified', 'domain': 'prompt-optimization', 'summary': '一站式業務管理平台，助你掌控銷售線、提升成交率。.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_deancourse_git_worktree_demo_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def deancourse_git_worktree_demo_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def deancourse_git_worktree_demo_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def deancourse_git_worktree_demo_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def deancourse_git_worktree_demo_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_deancourse_git_worktree_demo_available",
    "deancourse_git_worktree_demo_get_info",
    "deancourse_git_worktree_demo_memory_add",
    "deancourse_git_worktree_demo_memory_search",
    "deancourse_git_worktree_demo_run",
]
