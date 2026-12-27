"""LLM SR integration for OKTIMAS (10487/550) — neuro-symbolic.

Upstream : https://github.com/deep-symbolic-mathematics/LLM-SR
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | episode_stats | compress

What OKTIMAS does with it: [ICLR 2025 Oral] This is the official repo for the paper "LLM-SR" on Scientific Equation Discovery and Symbolic Regression with Large Language Models.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10487, 'slug': 'deep-symbolic-mathematics/LLM-SR', 'name': 'LLM SR', 'license': 'MIT', 'domain': 'neuro-symbolic', 'summary': '[ICLR 2025 Oral] This is the official repo for the paper "LLM-SR" on Scientific Equation Discovery and Symbolic Regression with Large Language Models.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_deep_symbolic_mathematics_llm_sr_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def deep_symbolic_mathematics_llm_sr_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def deep_symbolic_mathematics_llm_sr_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def deep_symbolic_mathematics_llm_sr_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def deep_symbolic_mathematics_llm_sr_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_deep_symbolic_mathematics_llm_sr_available",
    "deep_symbolic_mathematics_llm_sr_get_info",
    "deep_symbolic_mathematics_llm_sr_memory_add",
    "deep_symbolic_mathematics_llm_sr_memory_search",
    "deep_symbolic_mathematics_llm_sr_run",
]
