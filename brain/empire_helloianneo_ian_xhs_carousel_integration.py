"""Ian Xhs Carousel integration for OKTIMAS (11251/550) — prompt-optimization.

Upstream : https://github.com/helloianneo/ian-xhs-carousel
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 把文章、案例或笔记排成 3:4 小红书图文 | 1080×1440 | 20 个母版 | 浅色 / 深色 | Claude Code Skill.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 11251, 'slug': 'helloianneo/ian-xhs-carousel', 'name': 'Ian Xhs Carousel', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': '把文章、案例或笔记排成 3:4 小红书图文 | 1080×1440 | 20 个母版 | 浅色 / 深色 | Claude Code Skill.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_helloianneo_ian_xhs_carousel_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def helloianneo_ian_xhs_carousel_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def helloianneo_ian_xhs_carousel_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def helloianneo_ian_xhs_carousel_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def helloianneo_ian_xhs_carousel_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_helloianneo_ian_xhs_carousel_available",
    "helloianneo_ian_xhs_carousel_get_info",
    "helloianneo_ian_xhs_carousel_memory_add",
    "helloianneo_ian_xhs_carousel_memory_search",
    "helloianneo_ian_xhs_carousel_run",
]
