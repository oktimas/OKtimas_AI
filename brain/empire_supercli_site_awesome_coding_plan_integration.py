"""Awesome Coding Plan integration for OKTIMAS (6892/550) — agent-architecture.

Upstream : https://github.com/supercli-site/awesome-coding-plan
License  : CC-BY-4.0
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: TokenPlan：AI 编程套餐与 API 价格对比，涵盖云厂商 Coding / Token Plan、缓存与峰谷计费、模型性价比及官方购买入口。 / AI coding plans, API pricing and model value comparisons.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6892, 'slug': 'supercli-site/awesome-coding-plan', 'name': 'Awesome Coding Plan', 'license': 'CC-BY-4.0', 'domain': 'agent-architecture', 'summary': 'TokenPlan：AI 编程套餐与 API 价格对比，涵盖云厂商 Coding / Token Plan、缓存与峰谷计费、模型性价比及官方购买入口。 / AI coding plans, API pricing and model value comparisons.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Creative Commons Attribution 4.0 International'}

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


def is_supercli_site_awesome_coding_plan_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def supercli_site_awesome_coding_plan_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def supercli_site_awesome_coding_plan_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def supercli_site_awesome_coding_plan_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def supercli_site_awesome_coding_plan_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_supercli_site_awesome_coding_plan_available",
    "supercli_site_awesome_coding_plan_get_info",
    "supercli_site_awesome_coding_plan_memory_add",
    "supercli_site_awesome_coding_plan_memory_search",
    "supercli_site_awesome_coding_plan_run",
]
