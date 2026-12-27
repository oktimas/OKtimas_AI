"""Container Use integration for OKTIMAS (1152/550) — sandbox-runtime.

Upstream : https://github.com/dagger/container-use
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | sandbox_plan | mount_policy | egress_policy | isolation_check | exec_plan

What OKTIMAS does with it: Gives each coding agent its own isolated container environment with git-backed checkpoints and merge-back.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1152, 'slug': 'dagger/container-use', 'name': 'Container Use', 'license': 'Apache-2.0', 'domain': 'sandbox-runtime', 'summary': 'Gives each coding agent its own isolated container environment with git-backed checkpoints and merge-back.', 'extra_ops': ['sandbox_plan', 'mount_policy', 'egress_policy'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_dagger_container_use_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def dagger_container_use_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def dagger_container_use_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def dagger_container_use_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def dagger_container_use_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_dagger_container_use_available",
    "dagger_container_use_get_info",
    "dagger_container_use_memory_add",
    "dagger_container_use_memory_search",
    "dagger_container_use_run",
]
