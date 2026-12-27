"""Fay Desk integration for OKTIMAS (6221/550) — agent-architecture.

Upstream : https://github.com/TheRamU/fay-desk
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 高性能数字人桌面应用框架，开箱即用，集成了AI对话与动态壁纸，即使在较低性能的设备上也能流畅运行数字人.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6221, 'slug': 'TheRamU/fay-desk', 'name': 'Fay Desk', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': '高性能数字人桌面应用框架，开箱即用，集成了AI对话与动态壁纸，即使在较低性能的设备上也能流畅运行数字人.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_theramu_fay_desk_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def theramu_fay_desk_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def theramu_fay_desk_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def theramu_fay_desk_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def theramu_fay_desk_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_theramu_fay_desk_available",
    "theramu_fay_desk_get_info",
    "theramu_fay_desk_memory_add",
    "theramu_fay_desk_memory_search",
    "theramu_fay_desk_run",
]
