"""Academic Agents Studio integration for OKTIMAS (6461/550) — model-family.

Upstream : https://github.com/MAX-API-Next/Academic-Agents-Studio
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | model_card | config_review | quant_plan | train_plan

What OKTIMAS does with it: Academic Agents Studio 是一款面向学术研究人员、教育工作者和学生的新一代开源学术研究全流程智能体应用服务平台，基于多模型（GPT、Claude、Deepseek、Qwen等）与智能体协议，提供论文专利写作、文献综述、代码解析、多语言翻译、可视化图表和在线检索等一体化学术功能；基于 Gradio的界面，支持科技感输入区、插件扩展、自定义模型与外部…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6461, 'slug': 'MAX-API-Next/Academic-Agents-Studio', 'name': 'Academic Agents Studio', 'license': 'GPL-3.0', 'domain': 'model-family', 'summary': 'Academic Agents Studio 是一款面向学术研究人员、教育工作者和学生的新一代开源学术研究全流程智能体应用服务平台，基于多模型（GPT、Claude、Deepseek、Qwen等）与智能体协议，提供论文专利写作、文献综述、代码解析、多语言翻译、可视化图表和在线检索等一体化学术功能；基于 Gradio的界面，支持科技感输入区、插件扩展、自定义模型与外部…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU General Public License v3.0'}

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


def is_max_api_next_academic_agents_studio_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def max_api_next_academic_agents_studio_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def max_api_next_academic_agents_studio_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def max_api_next_academic_agents_studio_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def max_api_next_academic_agents_studio_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_max_api_next_academic_agents_studio_available",
    "max_api_next_academic_agents_studio_get_info",
    "max_api_next_academic_agents_studio_memory_add",
    "max_api_next_academic_agents_studio_memory_search",
    "max_api_next_academic_agents_studio_run",
]
