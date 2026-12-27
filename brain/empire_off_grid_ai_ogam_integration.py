"""OGAM integration for OKTIMAS (2965/550) — inference-serving.

Upstream : https://github.com/off-grid-ai/OGAM
License  : MIT
Tier     : native-offline
Ops      : demo | action_plan | capacity | quant_plan | config_review

What OKTIMAS does with it: Offline AI toolkit for phone or Mac: GGUF LLMs, vision, Whisper speech-to-text, image generation and tool calling.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2965, 'slug': 'off-grid-ai/OGAM', 'name': 'OGAM', 'license': 'MIT', 'domain': 'inference-serving', 'summary': 'Offline AI toolkit for phone or Mac: GGUF LLMs, vision, Whisper speech-to-text, image generation and tool calling.', 'extra_ops': ['action_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_off_grid_ai_ogam_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def off_grid_ai_ogam_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def off_grid_ai_ogam_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def off_grid_ai_ogam_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def off_grid_ai_ogam_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_off_grid_ai_ogam_available",
    "off_grid_ai_ogam_get_info",
    "off_grid_ai_ogam_memory_add",
    "off_grid_ai_ogam_memory_search",
    "off_grid_ai_ogam_run",
]
