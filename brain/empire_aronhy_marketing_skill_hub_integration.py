"""Marketing Skill Hub integration for OKTIMAS (9556/550) — prompt-optimization.

Upstream : https://github.com/aronhy/marketing-skill-hub
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 海外营销 Agent Skills (EN + 中文) for Claude, Codex & Cursor: Meta / Google / TikTok ads, multi-angle ad copy, UGC video teardown, campaign reviews, cold email & 开发信, creators, email marketing.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9556, 'slug': 'aronhy/marketing-skill-hub', 'name': 'Marketing Skill Hub', 'license': 'NOASSERTION', 'domain': 'prompt-optimization', 'summary': '海外营销 Agent Skills (EN + 中文) for Claude, Codex & Cursor: Meta / Google / TikTok ads, multi-angle ad copy, UGC video teardown, campaign reviews, cold email & 开发信, creators, email marketing.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_aronhy_marketing_skill_hub_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def aronhy_marketing_skill_hub_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def aronhy_marketing_skill_hub_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def aronhy_marketing_skill_hub_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def aronhy_marketing_skill_hub_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_aronhy_marketing_skill_hub_available",
    "aronhy_marketing_skill_hub_get_info",
    "aronhy_marketing_skill_hub_memory_add",
    "aronhy_marketing_skill_hub_memory_search",
    "aronhy_marketing_skill_hub_run",
]
