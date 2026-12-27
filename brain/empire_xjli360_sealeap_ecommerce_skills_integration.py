"""Sealeap Ecommerce Skills integration for OKTIMAS (6800/550) — prompt-optimization.

Upstream : https://github.com/xjli360/sealeap-ecommerce-skills
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 198 MIT-licensed Agent Skills for Shopify, Etsy, eBay, TikTok Shop, Walmart, Mercado Libre, OZON and Wayfair. Includes MPstats-backed OZON workflows and Wayfair wholesale economics / multi-carton tools. SeaLeap · sealeap.cn.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6800, 'slug': 'xjli360/sealeap-ecommerce-skills', 'name': 'Sealeap Ecommerce Skills', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': '198 MIT-licensed Agent Skills for Shopify, Etsy, eBay, TikTok Shop, Walmart, Mercado Libre, OZON and Wayfair. Includes MPstats-backed OZON workflows and Wayfair wholesale economics / multi-carton tools. SeaLeap · sealeap.cn.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_xjli360_sealeap_ecommerce_skills_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def xjli360_sealeap_ecommerce_skills_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def xjli360_sealeap_ecommerce_skills_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def xjli360_sealeap_ecommerce_skills_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def xjli360_sealeap_ecommerce_skills_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_xjli360_sealeap_ecommerce_skills_available",
    "xjli360_sealeap_ecommerce_skills_get_info",
    "xjli360_sealeap_ecommerce_skills_memory_add",
    "xjli360_sealeap_ecommerce_skills_memory_search",
    "xjli360_sealeap_ecommerce_skills_run",
]
