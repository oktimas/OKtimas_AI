"""gitea integration for OKTIMAS (7973/550) — vcs-release.

Upstream : https://github.com/go-gitea/gitea
License  : MIT
Tier     : native-offline
Ops      : demo | commit_plan | changelog | semver_bump | pr_review | release_plan | history_plan | update_plan

What OKTIMAS does with it: Gitea (go-gitea) — commit plans, changelogs, semver bumps, PR review and release plans.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7973, 'slug': 'go-gitea/gitea', 'name': 'gitea', 'license': 'MIT', 'domain': 'vcs-release', 'summary': 'Gitea (go-gitea) — commit plans, changelogs, semver bumps, PR review and release plans.', 'link_status': 'metadata-only', 'license_verified': True, 'license_detail': 'MIT (metadata from LICENSE)'}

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


def is_go_gitea_gitea_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def go_gitea_gitea_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def go_gitea_gitea_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def go_gitea_gitea_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def go_gitea_gitea_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_go_gitea_gitea_available",
    "go_gitea_gitea_get_info",
    "go_gitea_gitea_memory_add",
    "go_gitea_gitea_memory_search",
    "go_gitea_gitea_run",
]
