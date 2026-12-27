"""Ghost Job integration for OKTIMAS (10433/550) — agent-architecture.

Upstream : https://github.com/InfernalAzazel/ghost-job
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 🤖 免费的 BOSS直聘自动投递桌面软件：AI 筛选岗位、简历匹配打分、自动打招呼与自动回复 HR，支持 Windows / macOS / Linux。Free AI auto-apply app for BOSS Zhipin.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10433, 'slug': 'InfernalAzazel/ghost-job', 'name': 'Ghost Job', 'license': 'NOASSERTION', 'domain': 'agent-architecture', 'summary': '🤖 免费的 BOSS直聘自动投递桌面软件：AI 筛选岗位、简历匹配打分、自动打招呼与自动回复 HR，支持 Windows / macOS / Linux。Free AI auto-apply app for BOSS Zhipin.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_infernalazazel_ghost_job_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def infernalazazel_ghost_job_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def infernalazazel_ghost_job_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def infernalazazel_ghost_job_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def infernalazazel_ghost_job_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_infernalazazel_ghost_job_available",
    "infernalazazel_ghost_job_get_info",
    "infernalazazel_ghost_job_memory_add",
    "infernalazazel_ghost_job_memory_search",
    "infernalazazel_ghost_job_run",
]
