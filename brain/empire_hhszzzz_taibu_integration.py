"""Taibu integration for OKTIMAS (3634/550) — prompt-optimization.

Upstream : https://github.com/hhszzzz/taibu
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 命理分析 Agent，涵盖八字、紫微、六爻、梅花、奇门、大/小六壬、占星术、太乙神数、塔罗、MBTI、面/手相、合盘、每日/每月运势、周公解梦等。支持MCP和Skills.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3634, 'slug': 'hhszzzz/taibu', 'name': 'Taibu', 'license': 'NOASSERTION', 'domain': 'prompt-optimization', 'summary': '命理分析 Agent，涵盖八字、紫微、六爻、梅花、奇门、大/小六壬、占星术、太乙神数、塔罗、MBTI、面/手相、合盘、每日/每月运势、周公解梦等。支持MCP和Skills.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_hhszzzz_taibu_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def hhszzzz_taibu_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def hhszzzz_taibu_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def hhszzzz_taibu_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def hhszzzz_taibu_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_hhszzzz_taibu_available",
    "hhszzzz_taibu_get_info",
    "hhszzzz_taibu_memory_add",
    "hhszzzz_taibu_memory_search",
    "hhszzzz_taibu_run",
]
