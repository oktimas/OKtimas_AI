"""AI Code Helper integration for OKTIMAS (3921/550) — rag-graph.

Upstream : https://github.com/liyupi/ai-code-helper
License  : unverified
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: 基于 Spring Boot 3.5、Java 21、LangChain4j 与 Vue 3 打造的开源 AI 编程学习与求职辅导助手（AI Coding Assistant），由程序员鱼皮编程导航出品，适合希望快速入门 Java AI 全栈应用开发的程序员实战学习。项目以小而精的前后端分离架构，完整串联通义千问 Qwen 等大语言模型接入、AI Service 声明式开发、多轮对话记忆、结构化输出、RAG 向量知识库检索增强、Tool Calling…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3921, 'slug': 'liyupi/ai-code-helper', 'name': 'AI Code Helper', 'license': 'unverified', 'domain': 'rag-graph', 'summary': '基于 Spring Boot 3.5、Java 21、LangChain4j 与 Vue 3 打造的开源 AI 编程学习与求职辅导助手（AI Coding Assistant），由程序员鱼皮编程导航出品，适合希望快速入门 Java AI 全栈应用开发的程序员实战学习。项目以小而精的前后端分离架构，完整串联通义千问 Qwen 等大语言模型接入、AI Service 声明式开发、多轮对话记忆、结构化输出、RAG 向量知识库检索增强、Tool Calling…', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_liyupi_ai_code_helper_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def liyupi_ai_code_helper_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def liyupi_ai_code_helper_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def liyupi_ai_code_helper_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def liyupi_ai_code_helper_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_liyupi_ai_code_helper_available",
    "liyupi_ai_code_helper_get_info",
    "liyupi_ai_code_helper_memory_add",
    "liyupi_ai_code_helper_memory_search",
    "liyupi_ai_code_helper_run",
]
