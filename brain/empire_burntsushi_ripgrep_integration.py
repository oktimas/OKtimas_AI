"""ripgrep integration for OKTIMAS (3061/550) — dev-toolchain.

Upstream : https://github.com/BurntSushi/ripgrep
License  : unverified
Tier     : native-offline
Ops      : demo | toolchain_plan | version_resolve | env_matrix | hook_plan | build_cache_plan | shell_render | history_search | path_resolve | workflow_plan

What OKTIMAS does with it: ripgrep recursive regex search.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3061, 'slug': 'BurntSushi/ripgrep', 'name': 'ripgrep', 'license': 'unverified', 'domain': 'dev-toolchain', 'summary': 'ripgrep recursive regex search.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_burntsushi_ripgrep_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def burntsushi_ripgrep_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def burntsushi_ripgrep_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def burntsushi_ripgrep_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def burntsushi_ripgrep_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_burntsushi_ripgrep_available",
    "burntsushi_ripgrep_get_info",
    "burntsushi_ripgrep_memory_add",
    "burntsushi_ripgrep_memory_search",
    "burntsushi_ripgrep_run",
]
