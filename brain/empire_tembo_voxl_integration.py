"""Voxl integration for OKTIMAS (92 · tembo/voxl) — desktop-automation.

Upstream : https://github.com/tembo/voxl
License  : MIT
Tier     : native-offline
Ops      : demo | action_plan | window_map | selector_strategy | risk_check

What OKTIMAS does with it: extremely fast web remote desktop streaming — planning, validation and estimation over the public contract.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'tembo/voxl', 'name': 'Voxl', 'license': 'MIT', 'domain': 'desktop-automation', 'summary': 'extremely fast web remote desktop streaming — planning, validation and estimation over the public contract.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 92, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/tembo/voxl', 'stars': 2228, 'language': 'Rust', 'size_kb': 890, 'default_branch': 'main', 'pushed_at': '2026-12-14T22:50:32Z', 'archived': False, 'w2': True, 'num': 10433}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_tembo_voxl_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tembo_voxl_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tembo_voxl_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tembo_voxl_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tembo_voxl_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_tembo_voxl_available", "tembo_voxl_get_info",
    "tembo_voxl_memory_add", "tembo_voxl_memory_search", "tembo_voxl_run",
]
