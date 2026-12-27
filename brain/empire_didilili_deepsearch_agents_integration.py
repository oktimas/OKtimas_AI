"""Deepsearch Agents integration for OKTIMAS (11416/550) — rag-graph.

Upstream : https://github.com/didilili/deepsearch-agents
License  : unverified
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: 🔎 深度研搜对话式多智能体 AI Agents，最适合系统学习 DeepAgents 的实战项目｜AI Deep Research Agent 实战 · LangGraph + RAGFlow + Tavily + FastAPI + WebSocket 从0到工程化落地。前后端完整代码全栈可跑，Docker 环境一键部署，配套 ai-agents-from-zero 免费教程与章节代码分支。适合系统学习大模型应用、多智能体 Agent 和企业级 AI 工程落地.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 11416, 'slug': 'didilili/deepsearch-agents', 'name': 'Deepsearch Agents', 'license': 'unverified', 'domain': 'rag-graph', 'summary': '🔎 深度研搜对话式多智能体 AI Agents，最适合系统学习 DeepAgents 的实战项目｜AI Deep Research Agent 实战 · LangGraph + RAGFlow + Tavily + FastAPI + WebSocket 从0到工程化落地。前后端完整代码全栈可跑，Docker 环境一键部署，配套 ai-agents-from-zero 免费教程与章节代码分支。适合系统学习大模型应用、多智能体 Agent 和企业级 AI 工程落地.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_didilili_deepsearch_agents_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def didilili_deepsearch_agents_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def didilili_deepsearch_agents_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def didilili_deepsearch_agents_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def didilili_deepsearch_agents_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_didilili_deepsearch_agents_available",
    "didilili_deepsearch_agents_get_info",
    "didilili_deepsearch_agents_memory_add",
    "didilili_deepsearch_agents_memory_search",
    "didilili_deepsearch_agents_run",
]
