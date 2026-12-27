"""Hallo integration for OKTIMAS (1477/550) — talking-head.

Upstream : https://github.com/fudan-generative-vision/hallo
License  : MIT
Tier     : native-offline
Ops      : demo | talking_head_plan | portrait_plan | lip_sync_plan

What OKTIMAS does with it: Diffusion-based portrait animation driven by audio.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1477, 'slug': 'fudan-generative-vision/hallo', 'name': 'Hallo', 'license': 'MIT', 'domain': 'talking-head', 'summary': 'Diffusion-based portrait animation driven by audio.', 'extra_ops': ['talking_head_plan', 'portrait_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_fudan_generative_vision_hallo_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def fudan_generative_vision_hallo_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def fudan_generative_vision_hallo_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def fudan_generative_vision_hallo_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def fudan_generative_vision_hallo_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_fudan_generative_vision_hallo_available",
    "fudan_generative_vision_hallo_get_info",
    "fudan_generative_vision_hallo_memory_add",
    "fudan_generative_vision_hallo_memory_search",
    "fudan_generative_vision_hallo_run",
]
