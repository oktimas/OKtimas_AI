"""Moshen integration for OKTIMAS (5684/550) — agent-architecture.

Upstream : https://github.com/M1r0er/moshen
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 墨参 MoShen · 个人写作 Agent — 自整理资料、自核对设定、自追踪伏笔，但不代你动笔.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5684, 'slug': 'M1r0er/moshen', 'name': 'Moshen', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': '墨参 MoShen · 个人写作 Agent — 自整理资料、自核对设定、自追踪伏笔，但不代你动笔.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_m1r0er_moshen_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def m1r0er_moshen_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def m1r0er_moshen_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def m1r0er_moshen_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def m1r0er_moshen_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_m1r0er_moshen_available",
    "m1r0er_moshen_get_info",
    "m1r0er_moshen_memory_add",
    "m1r0er_moshen_memory_search",
    "m1r0er_moshen_run",
]
