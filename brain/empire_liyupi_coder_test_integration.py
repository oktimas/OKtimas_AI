"""Coder Test integration for OKTIMAS (6605/550) — model-family.

Upstream : https://github.com/liyupi/coder-test
License  : unverified
Tier     : native-offline
Ops      : demo | model_card | config_review | quant_plan | train_plan

What OKTIMAS does with it: 由程序员鱼皮在编程导航全程直播打造的 AI 程序员技术练兵场全栈实战项目，基于 Spring Boot 3、Java 21、LangChain4j、通义千问大模型与 Vue 3 构建，面向前后端、测试、运维与算法等方向检验和提升工程能力。平台通过 AI 模拟真实企业业务场景智能生成技术挑战关卡，支持拖拽式方案组合答题、薪资动态评估、架构图与流程图自动渲染、个性化学习建议、面试题智能推荐以及成长历史记录追踪。项目全面实践 Vibe Coding、LangChain4j…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6605, 'slug': 'liyupi/coder-test', 'name': 'Coder Test', 'license': 'unverified', 'domain': 'model-family', 'summary': '由程序员鱼皮在编程导航全程直播打造的 AI 程序员技术练兵场全栈实战项目，基于 Spring Boot 3、Java 21、LangChain4j、通义千问大模型与 Vue 3 构建，面向前后端、测试、运维与算法等方向检验和提升工程能力。平台通过 AI 模拟真实企业业务场景智能生成技术挑战关卡，支持拖拽式方案组合答题、薪资动态评估、架构图与流程图自动渲染、个性化学习建议、面试题智能推荐以及成长历史记录追踪。项目全面实践 Vibe Coding、LangChain4j…', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_liyupi_coder_test_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def liyupi_coder_test_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def liyupi_coder_test_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def liyupi_coder_test_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def liyupi_coder_test_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_liyupi_coder_test_available",
    "liyupi_coder_test_get_info",
    "liyupi_coder_test_memory_add",
    "liyupi_coder_test_memory_search",
    "liyupi_coder_test_run",
]
