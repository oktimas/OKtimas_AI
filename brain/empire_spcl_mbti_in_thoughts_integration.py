"""MBTI In Thoughts integration for OKTIMAS (6047/550) — prompt-optimization.

Upstream : https://github.com/spcl/MBTI-in-Thoughts
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Official Implementation of "Psychologically Enhanced AI Agents".

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6047, 'slug': 'spcl/MBTI-in-Thoughts', 'name': 'MBTI In Thoughts', 'license': 'NOASSERTION', 'domain': 'prompt-optimization', 'summary': 'Official Implementation of "Psychologically Enhanced AI Agents".', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_spcl_mbti_in_thoughts_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def spcl_mbti_in_thoughts_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def spcl_mbti_in_thoughts_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def spcl_mbti_in_thoughts_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def spcl_mbti_in_thoughts_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_spcl_mbti_in_thoughts_available",
    "spcl_mbti_in_thoughts_get_info",
    "spcl_mbti_in_thoughts_memory_add",
    "spcl_mbti_in_thoughts_memory_search",
    "spcl_mbti_in_thoughts_run",
]
