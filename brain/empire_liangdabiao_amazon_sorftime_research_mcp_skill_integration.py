"""Amazon Sorftime Research MCP Skill integration for OKTIMAS (3314/550) — prompt-optimization.

Upstream : https://github.com/liangdabiao/amazon-sorftime-research-MCP-skill
License  : unverified
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 亚马逊选品 之 Listing全维度穿透分析报告 加上 全品类分析 ，关键词分析，差评分析 ，市场调研 等等。codex/claude code agent skill, amazon sorftime MCP/西柚mcp/sif mcp/卖家精灵sellersprite 智能体skill. 亚马逊跨境电商skill工具集。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3314, 'slug': 'liangdabiao/amazon-sorftime-research-MCP-skill', 'name': 'Amazon Sorftime Research MCP Skill', 'license': 'unverified', 'domain': 'prompt-optimization', 'summary': '亚马逊选品 之 Listing全维度穿透分析报告 加上 全品类分析 ，关键词分析，差评分析 ，市场调研 等等。codex/claude code agent skill, amazon sorftime MCP/西柚mcp/sif mcp/卖家精灵sellersprite 智能体skill. 亚马逊跨境电商skill工具集。.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_liangdabiao_amazon_sorftime_research_mcp_skill_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def liangdabiao_amazon_sorftime_research_mcp_skill_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def liangdabiao_amazon_sorftime_research_mcp_skill_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def liangdabiao_amazon_sorftime_research_mcp_skill_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def liangdabiao_amazon_sorftime_research_mcp_skill_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_liangdabiao_amazon_sorftime_research_mcp_skill_available",
    "liangdabiao_amazon_sorftime_research_mcp_skill_get_info",
    "liangdabiao_amazon_sorftime_research_mcp_skill_memory_add",
    "liangdabiao_amazon_sorftime_research_mcp_skill_memory_search",
    "liangdabiao_amazon_sorftime_research_mcp_skill_run",
]
