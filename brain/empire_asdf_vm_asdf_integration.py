"""asdf integration for OKTIMAS (716/550) — dev-toolchain.

Upstream : https://github.com/asdf-vm/asdf
License  : MIT
Tier     : native-offline
Ops      : demo | version_resolve | path_resolve | toolchain_plan | env_matrix | hook_plan | build_cache_plan | shell_render | history_search | workflow_plan

What OKTIMAS does with it: Pluggable version manager that switches language runtimes via shims.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 716, 'slug': 'asdf-vm/asdf', 'name': 'asdf', 'license': 'MIT', 'domain': 'dev-toolchain', 'summary': 'Pluggable version manager that switches language runtimes via shims.', 'extra_ops': ['version_resolve', 'path_resolve'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_asdf_vm_asdf_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def asdf_vm_asdf_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def asdf_vm_asdf_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def asdf_vm_asdf_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def asdf_vm_asdf_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_asdf_vm_asdf_available",
    "asdf_vm_asdf_get_info",
    "asdf_vm_asdf_memory_add",
    "asdf_vm_asdf_memory_search",
    "asdf_vm_asdf_run",
]
