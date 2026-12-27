"""Gitpod integration for OKTIMAS (1881/550) — dev-toolchain.

Upstream : https://github.com/gitpod-io/gitpod
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | toolchain_plan | version_resolve | env_matrix | hook_plan | build_cache_plan | shell_render | history_search | path_resolve | workflow_plan

What OKTIMAS does with it: Ephemeral cloud development environments from a repo.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1881, 'slug': 'gitpod-io/gitpod', 'name': 'Gitpod', 'license': 'AGPL-3.0', 'domain': 'dev-toolchain', 'summary': 'Ephemeral cloud development environments from a repo.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE.md)'}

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


def is_gitpod_io_gitpod_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def gitpod_io_gitpod_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def gitpod_io_gitpod_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def gitpod_io_gitpod_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def gitpod_io_gitpod_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_gitpod_io_gitpod_available",
    "gitpod_io_gitpod_get_info",
    "gitpod_io_gitpod_memory_add",
    "gitpod_io_gitpod_memory_search",
    "gitpod_io_gitpod_run",
]
