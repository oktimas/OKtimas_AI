"""Gensokyo LLM integration for OKTIMAS (7409/550) — inference-serving.

Upstream : https://github.com/Hoshinonyaruko/Gensokyo-llm
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | capacity | quant_plan | config_review

What OKTIMAS does with it: 开源的智能体项目 支持6种聊天平台 Onebotv11一对多连接 流式信息 agent 对话keyboard气泡生成 支持10+大模型接口(持续更新) 具有将多种大模型接口转化为带有上下文的通用格式的能力.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7409, 'slug': 'Hoshinonyaruko/Gensokyo-llm', 'name': 'Gensokyo LLM', 'license': 'GPL-3.0', 'domain': 'inference-serving', 'summary': '开源的智能体项目 支持6种聊天平台 Onebotv11一对多连接 流式信息 agent 对话keyboard气泡生成 支持10+大模型接口(持续更新) 具有将多种大模型接口转化为带有上下文的通用格式的能力.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU General Public License v3.0'}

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


def is_hoshinonyaruko_gensokyo_llm_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def hoshinonyaruko_gensokyo_llm_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def hoshinonyaruko_gensokyo_llm_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def hoshinonyaruko_gensokyo_llm_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def hoshinonyaruko_gensokyo_llm_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_hoshinonyaruko_gensokyo_llm_available",
    "hoshinonyaruko_gensokyo_llm_get_info",
    "hoshinonyaruko_gensokyo_llm_memory_add",
    "hoshinonyaruko_gensokyo_llm_memory_search",
    "hoshinonyaruko_gensokyo_llm_run",
]
