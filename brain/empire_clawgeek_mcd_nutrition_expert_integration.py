"""Mcd Nutrition Expert integration for OKTIMAS (5864/550) — prompt-optimization.

Upstream : https://github.com/clawgeek/mcd-nutrition-expert
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 身材管控期也想吃麦当劳？这个专家会帮你根据每日消耗搭配麦麦套餐。基于 SP 矩阵理论，打通麦当劳官方 MCP Server 的营养选型与点餐闭环（35 个官方工具 · 14 个 REST 接口 · 零第三方前端依赖）。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5864, 'slug': 'clawgeek/mcd-nutrition-expert', 'name': 'Mcd Nutrition Expert', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': '身材管控期也想吃麦当劳？这个专家会帮你根据每日消耗搭配麦麦套餐。基于 SP 矩阵理论，打通麦当劳官方 MCP Server 的营养选型与点餐闭环（35 个官方工具 · 14 个 REST 接口 · 零第三方前端依赖）。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_clawgeek_mcd_nutrition_expert_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def clawgeek_mcd_nutrition_expert_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def clawgeek_mcd_nutrition_expert_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def clawgeek_mcd_nutrition_expert_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def clawgeek_mcd_nutrition_expert_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_clawgeek_mcd_nutrition_expert_available",
    "clawgeek_mcd_nutrition_expert_get_info",
    "clawgeek_mcd_nutrition_expert_memory_add",
    "clawgeek_mcd_nutrition_expert_memory_search",
    "clawgeek_mcd_nutrition_expert_run",
]
