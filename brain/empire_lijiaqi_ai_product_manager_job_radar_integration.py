"""Job Radar integration for OKTIMAS (4604/550) — prompt-optimization.

Upstream : https://github.com/lijiaqi-AI-Product-Manager/job_radar
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 给 AI 助手的求职搜索技能：中国校招、实习、社招与招聘日历。自然语言提问，获取岗位要求、来源链接与投递入口；支持 Skill / MCP。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4604, 'slug': 'lijiaqi-AI-Product-Manager/job_radar', 'name': 'Job Radar', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': '给 AI 助手的求职搜索技能：中国校招、实习、社招与招聘日历。自然语言提问，获取岗位要求、来源链接与投递入口；支持 Skill / MCP。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_lijiaqi_ai_product_manager_job_radar_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def lijiaqi_ai_product_manager_job_radar_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def lijiaqi_ai_product_manager_job_radar_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def lijiaqi_ai_product_manager_job_radar_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def lijiaqi_ai_product_manager_job_radar_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_lijiaqi_ai_product_manager_job_radar_available",
    "lijiaqi_ai_product_manager_job_radar_get_info",
    "lijiaqi_ai_product_manager_job_radar_memory_add",
    "lijiaqi_ai_product_manager_job_radar_memory_search",
    "lijiaqi_ai_product_manager_job_radar_run",
]
