"""Cumcm Live Workflow Skill integration for OKTIMAS (7014/550) — prompt-optimization.

Upstream : https://github.com/haoxilin/cumcm-live-workflow-skill
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 一套面向 AI Agent 的数学建模竞赛全流程 Skill，支持**国赛（CUMCM）与美赛（MCM/ICM）**自动切换。涵盖环境自检、读题建模、出图排版（LaTeX）、交叉审阅、结果表校验、AI 合规自查与打包提交。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7014, 'slug': 'haoxilin/cumcm-live-workflow-skill', 'name': 'Cumcm Live Workflow Skill', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': '一套面向 AI Agent 的数学建模竞赛全流程 Skill，支持**国赛（CUMCM）与美赛（MCM/ICM）**自动切换。涵盖环境自检、读题建模、出图排版（LaTeX）、交叉审阅、结果表校验、AI 合规自查与打包提交。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_haoxilin_cumcm_live_workflow_skill_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def haoxilin_cumcm_live_workflow_skill_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def haoxilin_cumcm_live_workflow_skill_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def haoxilin_cumcm_live_workflow_skill_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def haoxilin_cumcm_live_workflow_skill_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_haoxilin_cumcm_live_workflow_skill_available",
    "haoxilin_cumcm_live_workflow_skill_get_info",
    "haoxilin_cumcm_live_workflow_skill_memory_add",
    "haoxilin_cumcm_live_workflow_skill_memory_search",
    "haoxilin_cumcm_live_workflow_skill_run",
]
