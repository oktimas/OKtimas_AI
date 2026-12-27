"""FlySecAgent integration for OKTIMAS (4845/550) — agent-architecture.

Upstream : https://github.com/hnking-star/FlySecAgent
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: FlySecAgent 是面向 AI Agent 的插件式 API 台账与测试记忆服务，通过 Hook 或适配器采集工具执行记录，自动整理接口、参数、测试过程与证据，并将增量记忆反馈给主 Agent。提供可视化工作台，支持接口追踪、测试历史回查与探索关系展示。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4845, 'slug': 'hnking-star/FlySecAgent', 'name': 'FlySecAgent', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'FlySecAgent 是面向 AI Agent 的插件式 API 台账与测试记忆服务，通过 Hook 或适配器采集工具执行记录，自动整理接口、参数、测试过程与证据，并将增量记忆反馈给主 Agent。提供可视化工作台，支持接口追踪、测试历史回查与探索关系展示。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_hnking_star_flysecagent_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def hnking_star_flysecagent_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def hnking_star_flysecagent_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def hnking_star_flysecagent_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def hnking_star_flysecagent_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_hnking_star_flysecagent_available",
    "hnking_star_flysecagent_get_info",
    "hnking_star_flysecagent_memory_add",
    "hnking_star_flysecagent_memory_search",
    "hnking_star_flysecagent_run",
]
