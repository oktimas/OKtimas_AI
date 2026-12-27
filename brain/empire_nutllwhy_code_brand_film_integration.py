"""Code Brand Film integration for OKTIMAS (5971/550) — prompt-optimization.

Upstream : https://github.com/nutllwhy/code-brand-film
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 用代码生成 15 秒品牌宣传片的 Agent Skill（HyperFrames + GSAP + Python 合成配乐）.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5971, 'slug': 'nutllwhy/code-brand-film', 'name': 'Code Brand Film', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': '用代码生成 15 秒品牌宣传片的 Agent Skill（HyperFrames + GSAP + Python 合成配乐）.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_nutllwhy_code_brand_film_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def nutllwhy_code_brand_film_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def nutllwhy_code_brand_film_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def nutllwhy_code_brand_film_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def nutllwhy_code_brand_film_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_nutllwhy_code_brand_film_available",
    "nutllwhy_code_brand_film_get_info",
    "nutllwhy_code_brand_film_memory_add",
    "nutllwhy_code_brand_film_memory_search",
    "nutllwhy_code_brand_film_run",
]
