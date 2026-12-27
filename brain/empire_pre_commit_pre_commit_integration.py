"""pre-commit integration for OKTIMAS (733/550) — dev-toolchain.

Upstream : https://github.com/pre-commit/pre-commit
License  : MIT
Tier     : native-offline
Ops      : demo | hook_plan | lint_plan | toolchain_plan | version_resolve | env_matrix | build_cache_plan | shell_render | history_search | path_resolve | workflow_plan

What OKTIMAS does with it: Framework that runs pinned linters from a config as git hooks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 733, 'slug': 'pre-commit/pre-commit', 'name': 'pre-commit', 'license': 'MIT', 'domain': 'dev-toolchain', 'summary': 'Framework that runs pinned linters from a config as git hooks.', 'extra_ops': ['hook_plan', 'lint_plan'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_pre_commit_pre_commit_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pre_commit_pre_commit_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pre_commit_pre_commit_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pre_commit_pre_commit_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pre_commit_pre_commit_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_pre_commit_pre_commit_available",
    "pre_commit_pre_commit_get_info",
    "pre_commit_pre_commit_memory_add",
    "pre_commit_pre_commit_memory_search",
    "pre_commit_pre_commit_run",
]
