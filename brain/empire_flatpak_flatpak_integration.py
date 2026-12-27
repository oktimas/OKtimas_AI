"""flatpak integration for OKTIMAS (2976/550) — dev-toolchain.

Upstream : https://github.com/flatpak/flatpak
License  : LGPL-2.1
Tier     : native-offline
Ops      : demo | toolchain_plan | version_resolve | env_matrix | hook_plan | build_cache_plan | shell_render | history_search | path_resolve | workflow_plan

What OKTIMAS does with it: Flatpak desktop application sandboxing and distribution.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2976, 'slug': 'flatpak/flatpak', 'name': 'flatpak', 'license': 'LGPL-2.1', 'domain': 'dev-toolchain', 'summary': 'Flatpak desktop application sandboxing and distribution.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'LGPL-2.1 (read from COPYING)'}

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


def is_flatpak_flatpak_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def flatpak_flatpak_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def flatpak_flatpak_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def flatpak_flatpak_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def flatpak_flatpak_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_flatpak_flatpak_available",
    "flatpak_flatpak_get_info",
    "flatpak_flatpak_memory_add",
    "flatpak_flatpak_memory_search",
    "flatpak_flatpak_run",
]
