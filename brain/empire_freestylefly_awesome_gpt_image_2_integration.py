"""Awesome GPT Image 2 integration for OKTIMAS (9466/550) — prompt-optimization.

Upstream : https://github.com/freestylefly/awesome-gpt-image-2
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Prompt as Code | GPT Image 2 / 2.5 提示词与案例库，530+ 个案例、20+ 套工业级模板与可复用 Skills，新增 2.5 同提示词对比专区，附完整提示词与生成记录，持续更新。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9466, 'slug': 'freestylefly/awesome-gpt-image-2', 'name': 'Awesome GPT Image 2', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'Prompt as Code | GPT Image 2 / 2.5 提示词与案例库，530+ 个案例、20+ 套工业级模板与可复用 Skills，新增 2.5 同提示词对比专区，附完整提示词与生成记录，持续更新。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_freestylefly_awesome_gpt_image_2_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def freestylefly_awesome_gpt_image_2_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def freestylefly_awesome_gpt_image_2_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def freestylefly_awesome_gpt_image_2_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def freestylefly_awesome_gpt_image_2_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_freestylefly_awesome_gpt_image_2_available",
    "freestylefly_awesome_gpt_image_2_get_info",
    "freestylefly_awesome_gpt_image_2_memory_add",
    "freestylefly_awesome_gpt_image_2_memory_search",
    "freestylefly_awesome_gpt_image_2_run",
]
