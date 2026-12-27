"""Growth Lab integration for OKTIMAS (319 · tsingyuai/growth-lab) — marketing-seo.

Upstream : https://github.com/tsingyuai/growth-lab
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | robots_parse | sitemap_parse | serp_parse | crawl_plan

What OKTIMAS does with it: An end-to-end growth tool that understands the product, fetch the data it needs, researches the market, executes campaigns, and reviews results to improve the next round of growth.… — SERP, robots/sitemap and crawl plans.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'tsingyuai/growth-lab', 'name': 'Growth Lab', 'license': 'Apache-2.0', 'domain': 'marketing-seo', 'summary': 'An end-to-end growth tool that understands the product, fetch the data it needs, researches the market, executes campaigns, and reviews results to improve the next round of growth.… — SERP, robots/sitemap and crawl plans.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache License 2.0', 'link_status': 'ok', 'user_num': 319, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/tsingyuai/growth-lab', 'stars': 1920, 'language': 'Python', 'size_kb': 996, 'default_branch': 'main', 'pushed_at': '2026-11-13T08:12:54Z', 'archived': False, 'w2': True, 'num': 10645}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_tsingyuai_growth_lab_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tsingyuai_growth_lab_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tsingyuai_growth_lab_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tsingyuai_growth_lab_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tsingyuai_growth_lab_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_tsingyuai_growth_lab_available", "tsingyuai_growth_lab_get_info",
    "tsingyuai_growth_lab_memory_add", "tsingyuai_growth_lab_memory_search", "tsingyuai_growth_lab_run",
]
