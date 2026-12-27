"""Awesome Amazon Ec Skills integration for OKTIMAS (10425/550) — prompt-optimization.

Upstream : https://github.com/hikari0511/awesome-amazon-ec-skills
License  : CC0-1.0
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 亚马逊跨境电商场景下的 Claude / AI Agent Skills 合集（中文优先，聚焦 Amazon 出海 + 1688 供货上游）.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10425, 'slug': 'hikari0511/awesome-amazon-ec-skills', 'name': 'Awesome Amazon Ec Skills', 'license': 'CC0-1.0', 'domain': 'prompt-optimization', 'summary': '亚马逊跨境电商场景下的 Claude / AI Agent Skills 合集（中文优先，聚焦 Amazon 出海 + 1688 供货上游）.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Creative Commons Zero v1.0 Universal'}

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


def is_hikari0511_awesome_amazon_ec_skills_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def hikari0511_awesome_amazon_ec_skills_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def hikari0511_awesome_amazon_ec_skills_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def hikari0511_awesome_amazon_ec_skills_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def hikari0511_awesome_amazon_ec_skills_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_hikari0511_awesome_amazon_ec_skills_available",
    "hikari0511_awesome_amazon_ec_skills_get_info",
    "hikari0511_awesome_amazon_ec_skills_memory_add",
    "hikari0511_awesome_amazon_ec_skills_memory_search",
    "hikari0511_awesome_amazon_ec_skills_run",
]
