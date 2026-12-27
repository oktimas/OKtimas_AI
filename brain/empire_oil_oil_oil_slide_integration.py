"""Oil Slide integration for OKTIMAS (10734/550) — prompt-optimization.

Upstream : https://github.com/oil-oil/oil-slide
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: AI presentation generator for agents: designs the whole deck as images first, then rebuilds every slide as editable HTML and native PPTX. Also 3:4 Xiaohongshu carousels. 先出整套设计稿，再变成能改字的 PPT。Web app: slide.oiloil.org.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10734, 'slug': 'oil-oil/oil-slide', 'name': 'Oil Slide', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'AI presentation generator for agents: designs the whole deck as images first, then rebuilds every slide as editable HTML and native PPTX. Also 3:4 Xiaohongshu carousels. 先出整套设计稿，再变成能改字的 PPT。Web app: slide.oiloil.org.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_oil_oil_oil_slide_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def oil_oil_oil_slide_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def oil_oil_oil_slide_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def oil_oil_oil_slide_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def oil_oil_oil_slide_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_oil_oil_oil_slide_available",
    "oil_oil_oil_slide_get_info",
    "oil_oil_oil_slide_memory_add",
    "oil_oil_oil_slide_memory_search",
    "oil_oil_oil_slide_run",
]
