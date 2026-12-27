"""pixi integration for OKTIMAS (719/550) — dev-toolchain.

Upstream : https://github.com/prefix-dev/pixi
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | env_matrix | version_resolve | toolchain_plan | hook_plan | build_cache_plan | shell_render | history_search | path_resolve | workflow_plan

What OKTIMAS does with it: Conda+PyPI project manager with lockfiles and cross-platform environments.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 719, 'slug': 'prefix-dev/pixi', 'name': 'pixi', 'license': 'BSD-3-Clause', 'domain': 'dev-toolchain', 'summary': 'Conda+PyPI project manager with lockfiles and cross-platform environments.', 'extra_ops': ['env_matrix', 'version_resolve'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE)'}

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


def is_prefix_dev_pixi_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def prefix_dev_pixi_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def prefix_dev_pixi_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def prefix_dev_pixi_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def prefix_dev_pixi_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_prefix_dev_pixi_available",
    "prefix_dev_pixi_get_info",
    "prefix_dev_pixi_memory_add",
    "prefix_dev_pixi_memory_search",
    "prefix_dev_pixi_run",
]
