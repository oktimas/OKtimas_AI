"""AI Agents In Action 2nd Edition Cn integration for OKTIMAS (11439/550) — agent-architecture.

Upstream : https://github.com/yixiangshijie/ai-agents-in-action-2nd-edition-cn
License  : unverified
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 本项目是《AI Agents in Action》第二版的中文译本，是一本智能体系统构建与应用的实战指南——目标不止于打造自主实体，更在于开发能够切实应对并解决现实问题的智能体。 全书从大语言模型（LLM）的基础应用出发，逐步深入到智能助手、多智能体系统与自主智能体的构建，系统讲解智能体系统的关键组成部分：角色、工具与行动、知识与记忆、检索与增强、推理与规划、评估与反馈。第二版将五个功能层作为组织原则，并新增 MCP…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 11439, 'slug': 'yixiangshijie/ai-agents-in-action-2nd-edition-cn', 'name': 'AI Agents In Action 2nd Edition Cn', 'license': 'unverified', 'domain': 'agent-architecture', 'summary': '本项目是《AI Agents in Action》第二版的中文译本，是一本智能体系统构建与应用的实战指南——目标不止于打造自主实体，更在于开发能够切实应对并解决现实问题的智能体。 全书从大语言模型（LLM）的基础应用出发，逐步深入到智能助手、多智能体系统与自主智能体的构建，系统讲解智能体系统的关键组成部分：角色、工具与行动、知识与记忆、检索与增强、推理与规划、评估与反馈。第二版将五个功能层作为组织原则，并新增 MCP…', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_yixiangshijie_ai_agents_in_action_2nd_edition_cn_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def yixiangshijie_ai_agents_in_action_2nd_edition_cn_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def yixiangshijie_ai_agents_in_action_2nd_edition_cn_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def yixiangshijie_ai_agents_in_action_2nd_edition_cn_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def yixiangshijie_ai_agents_in_action_2nd_edition_cn_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_yixiangshijie_ai_agents_in_action_2nd_edition_cn_available",
    "yixiangshijie_ai_agents_in_action_2nd_edition_cn_get_info",
    "yixiangshijie_ai_agents_in_action_2nd_edition_cn_memory_add",
    "yixiangshijie_ai_agents_in_action_2nd_edition_cn_memory_search",
    "yixiangshijie_ai_agents_in_action_2nd_edition_cn_run",
]
