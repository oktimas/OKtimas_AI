"""Cad To 3d integration for OKTIMAS (5024/550) — prompt-optimization.

Upstream : https://github.com/Wangtielong/cad-to-3d
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: CAD 平面图直出可交互 3D 建筑白模的 AI Agent Skill（支持平层 / 跃层 / 别墅 · 浏览器直开 · 原图 1:1 核对 · 自动截图验收）.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5024, 'slug': 'Wangtielong/cad-to-3d', 'name': 'Cad To 3d', 'license': 'NOASSERTION', 'domain': 'prompt-optimization', 'summary': 'CAD 平面图直出可交互 3D 建筑白模的 AI Agent Skill（支持平层 / 跃层 / 别墅 · 浏览器直开 · 原图 1:1 核对 · 自动截图验收）.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_wangtielong_cad_to_3d_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def wangtielong_cad_to_3d_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def wangtielong_cad_to_3d_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def wangtielong_cad_to_3d_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def wangtielong_cad_to_3d_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_wangtielong_cad_to_3d_available",
    "wangtielong_cad_to_3d_get_info",
    "wangtielong_cad_to_3d_memory_add",
    "wangtielong_cad_to_3d_memory_search",
    "wangtielong_cad_to_3d_run",
]
