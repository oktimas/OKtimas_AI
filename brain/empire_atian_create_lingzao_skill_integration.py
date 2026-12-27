"""Lingzao Skill integration for OKTIMAS (10089/550) — prompt-optimization.

Upstream : https://github.com/atian-create/lingzao-skill
License  : MIT-0
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 灵造 Skill：给 Agent 使用的小红书、抖音、公众号创作者公开内容研究工作流.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10089, 'slug': 'atian-create/lingzao-skill', 'name': 'Lingzao Skill', 'license': 'MIT-0', 'domain': 'prompt-optimization', 'summary': '灵造 Skill：给 Agent 使用的小红书、抖音、公众号创作者公开内容研究工作流.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT No Attribution'}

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


def is_atian_create_lingzao_skill_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def atian_create_lingzao_skill_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def atian_create_lingzao_skill_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def atian_create_lingzao_skill_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def atian_create_lingzao_skill_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_atian_create_lingzao_skill_available",
    "atian_create_lingzao_skill_get_info",
    "atian_create_lingzao_skill_memory_add",
    "atian_create_lingzao_skill_memory_search",
    "atian_create_lingzao_skill_run",
]
