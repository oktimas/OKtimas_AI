"""Hermes Agent Guide integration for OKTIMAS (3802/550) — agent-architecture.

Upstream : https://github.com/jwangkun/hermes-agent-guide
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Hermes Agent 是目前开源社区最具潜力的 AI Agent 框架之一。它继承了 OpenClaw 的优秀基因，在架构设计、记忆系统、技能生态和自动化能力上实现全面升级。但 Hermes 的文档分散在多个仓库和平台，缺乏一本系统性的中文指南。 本书填补的正是这个空白。全书 16 册、30 万+ 字，覆盖从安装部署到高阶开发、从个人玩赚到企业服务、从单 Agent 操控到多 Agent 编排的完整知识图谱。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3802, 'slug': 'jwangkun/hermes-agent-guide', 'name': 'Hermes Agent Guide', 'license': 'NOASSERTION', 'domain': 'agent-architecture', 'summary': 'Hermes Agent 是目前开源社区最具潜力的 AI Agent 框架之一。它继承了 OpenClaw 的优秀基因，在架构设计、记忆系统、技能生态和自动化能力上实现全面升级。但 Hermes 的文档分散在多个仓库和平台，缺乏一本系统性的中文指南。 本书填补的正是这个空白。全书 16 册、30 万+ 字，覆盖从安装部署到高阶开发、从个人玩赚到企业服务、从单 Agent 操控到多 Agent 编排的完整知识图谱。.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_jwangkun_hermes_agent_guide_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jwangkun_hermes_agent_guide_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jwangkun_hermes_agent_guide_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jwangkun_hermes_agent_guide_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jwangkun_hermes_agent_guide_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jwangkun_hermes_agent_guide_available",
    "jwangkun_hermes_agent_guide_get_info",
    "jwangkun_hermes_agent_guide_memory_add",
    "jwangkun_hermes_agent_guide_memory_search",
    "jwangkun_hermes_agent_guide_run",
]
