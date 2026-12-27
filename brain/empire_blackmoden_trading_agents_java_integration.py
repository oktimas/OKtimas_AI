"""Trading Agents Java integration for OKTIMAS (9610/550) — agent-architecture.

Upstream : https://github.com/BlackmodeN/trading-agents-java
License  : unverified
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 一个基于 Spring AI 的多智能体金融分析系统。全部基于最新行情数据、实时新闻，拒绝幻觉。多个 AI 专家分工协作、对抗辩论，产出可执行的投研决策；系统每日自动复盘持仓、反思决策对错，把经验教训沉淀到向量记忆，让下一次分析更聪明。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9610, 'slug': 'BlackmodeN/trading-agents-java', 'name': 'Trading Agents Java', 'license': 'unverified', 'domain': 'agent-architecture', 'summary': '一个基于 Spring AI 的多智能体金融分析系统。全部基于最新行情数据、实时新闻，拒绝幻觉。多个 AI 专家分工协作、对抗辩论，产出可执行的投研决策；系统每日自动复盘持仓、反思决策对错，把经验教训沉淀到向量记忆，让下一次分析更聪明。.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_blackmoden_trading_agents_java_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def blackmoden_trading_agents_java_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def blackmoden_trading_agents_java_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def blackmoden_trading_agents_java_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def blackmoden_trading_agents_java_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_blackmoden_trading_agents_java_available",
    "blackmoden_trading_agents_java_get_info",
    "blackmoden_trading_agents_java_memory_add",
    "blackmoden_trading_agents_java_memory_search",
    "blackmoden_trading_agents_java_run",
]
