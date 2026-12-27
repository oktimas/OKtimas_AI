"""Hbg Classical Poem Silk Video integration for OKTIMAS (4010/550) — prompt-optimization.

Upstream : https://github.com/Mr-funny/hbg-classical-poem-silk-video
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Agent Skill for turning Chinese classical poems into vertical Chinese-art videos with ImageGen stills, Docker I2V, calligraphy captions, retained ambience, BGM and final MP4 QA.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4010, 'slug': 'Mr-funny/hbg-classical-poem-silk-video', 'name': 'Hbg Classical Poem Silk Video', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'Agent Skill for turning Chinese classical poems into vertical Chinese-art videos with ImageGen stills, Docker I2V, calligraphy captions, retained ambience, BGM and final MP4 QA.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_mr_funny_hbg_classical_poem_silk_video_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mr_funny_hbg_classical_poem_silk_video_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mr_funny_hbg_classical_poem_silk_video_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mr_funny_hbg_classical_poem_silk_video_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mr_funny_hbg_classical_poem_silk_video_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mr_funny_hbg_classical_poem_silk_video_available",
    "mr_funny_hbg_classical_poem_silk_video_get_info",
    "mr_funny_hbg_classical_poem_silk_video_memory_add",
    "mr_funny_hbg_classical_poem_silk_video_memory_search",
    "mr_funny_hbg_classical_poem_silk_video_run",
]
