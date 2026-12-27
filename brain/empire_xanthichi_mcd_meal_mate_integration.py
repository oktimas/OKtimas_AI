"""Mcd Meal Mate integration for OKTIMAS (4750/550) — prompt-optimization.

Upstream : https://github.com/xanthichi/mcd-meal-mate
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: M餐搭子：基于麦当劳 MCP 实时菜单与营养数据的智能搭餐 Skill｜在线演示已上线.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4750, 'slug': 'xanthichi/mcd-meal-mate', 'name': 'Mcd Meal Mate', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'M餐搭子：基于麦当劳 MCP 实时菜单与营养数据的智能搭餐 Skill｜在线演示已上线.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_xanthichi_mcd_meal_mate_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def xanthichi_mcd_meal_mate_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def xanthichi_mcd_meal_mate_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def xanthichi_mcd_meal_mate_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def xanthichi_mcd_meal_mate_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_xanthichi_mcd_meal_mate_available",
    "xanthichi_mcd_meal_mate_get_info",
    "xanthichi_mcd_meal_mate_memory_add",
    "xanthichi_mcd_meal_mate_memory_search",
    "xanthichi_mcd_meal_mate_run",
]
