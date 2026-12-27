"""Brand Design Skill integration for OKTIMAS (4558/550) — prompt-optimization.

Upstream : https://github.com/ziguishian/brand-design-skill
License  : unverified
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Brand Design Skill 是一个 image-first 的 Codex 品牌设计 Skill。它通过对话式流程引导 Agent 完成苏格拉底式需求澄清、Logo 图像探索、最终图像 Logo 资产、行业化 VI 应用场景，以及高质量 HTML 品牌手册。|.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4558, 'slug': 'ziguishian/brand-design-skill', 'name': 'Brand Design Skill', 'license': 'unverified', 'domain': 'prompt-optimization', 'summary': 'Brand Design Skill 是一个 image-first 的 Codex 品牌设计 Skill。它通过对话式流程引导 Agent 完成苏格拉底式需求澄清、Logo 图像探索、最终图像 Logo 资产、行业化 VI 应用场景，以及高质量 HTML 品牌手册。|.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_ziguishian_brand_design_skill_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ziguishian_brand_design_skill_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ziguishian_brand_design_skill_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ziguishian_brand_design_skill_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ziguishian_brand_design_skill_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ziguishian_brand_design_skill_available",
    "ziguishian_brand_design_skill_get_info",
    "ziguishian_brand_design_skill_memory_add",
    "ziguishian_brand_design_skill_memory_search",
    "ziguishian_brand_design_skill_run",
]
