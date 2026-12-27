"""ZCF integration for OKTIMAS (2604/550) — dev-toolchain.

Upstream : https://github.com/UfoMiao/zcf
License  : MIT
Tier     : native-offline
Ops      : demo | toolchain_plan | hook_plan | version_resolve | env_matrix | build_cache_plan | shell_render | history_search | path_resolve | workflow_plan

What OKTIMAS does with it: Zero-Config Code Flow CLI: sets up AI coding tool configs, hooks and workflows.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2604, 'slug': 'UfoMiao/zcf', 'name': 'ZCF', 'license': 'MIT', 'domain': 'dev-toolchain', 'summary': 'Zero-Config Code Flow CLI: sets up AI coding tool configs, hooks and workflows.', 'extra_ops': ['toolchain_plan', 'hook_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_ufomiao_zcf_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ufomiao_zcf_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ufomiao_zcf_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ufomiao_zcf_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ufomiao_zcf_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ufomiao_zcf_available",
    "ufomiao_zcf_get_info",
    "ufomiao_zcf_memory_add",
    "ufomiao_zcf_memory_search",
    "ufomiao_zcf_run",
]
