"""Zhengxi Views integration for OKTIMAS (419 · lyra81604/zhengxi-views) — agent-skills.

Upstream : https://github.com/lyra81604/zhengxi-views
License  : MIT
Tier     : native-offline
Ops      : demo | skill_plan | skill_manifest_check | skill_token_budget | skill_matrix

What OKTIMAS does with it: 可溯源的郑希(易方达基金经理)投研 Agent Skill——基于他全部公开观点原文 + 有原话佐证的投资方法 + 全市场基金真实数据，能溯源问答、按他框架给基金打分，绝不杜撰。 仅研究学习辅助，不构成投资建议‼ website是郑希主页！ — agent-skill manifest checks, trigger planning and context budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'lyra81604/zhengxi-views', 'name': 'Zhengxi Views', 'license': 'MIT', 'domain': 'agent-skills', 'summary': '可溯源的郑希(易方达基金经理)投研 Agent Skill——基于他全部公开观点原文 + 有原话佐证的投资方法 + 全市场基金真实数据，能溯源问答、按他框架给基金打分，绝不杜撰。 仅研究学习辅助，不构成投资建议‼ website是郑希主页！ — agent-skill manifest checks, trigger planning and context budget.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 419, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/lyra81604/zhengxi-views', 'stars': 1795, 'language': 'Python', 'size_kb': 5081, 'default_branch': 'main', 'pushed_at': '2026-10-12T03:36:20Z', 'archived': False, 'w2': True, 'num': 10741}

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


def is_lyra81604_zhengxi_views_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def lyra81604_zhengxi_views_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def lyra81604_zhengxi_views_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def lyra81604_zhengxi_views_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def lyra81604_zhengxi_views_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_lyra81604_zhengxi_views_available", "lyra81604_zhengxi_views_get_info",
    "lyra81604_zhengxi_views_memory_add", "lyra81604_zhengxi_views_memory_search", "lyra81604_zhengxi_views_run",
]
