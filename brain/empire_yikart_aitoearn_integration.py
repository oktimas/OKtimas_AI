"""AiToEarn integration for OKTIMAS (9510/550) — prompt-optimization.

Upstream : https://github.com/yikart/AiToEarn
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Let's use AI to Earn!.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9510, 'slug': 'yikart/AiToEarn', 'name': 'AiToEarn', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': "Let's use AI to Earn!.", 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_yikart_aitoearn_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def yikart_aitoearn_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def yikart_aitoearn_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def yikart_aitoearn_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def yikart_aitoearn_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_yikart_aitoearn_available",
    "yikart_aitoearn_get_info",
    "yikart_aitoearn_memory_add",
    "yikart_aitoearn_memory_search",
    "yikart_aitoearn_run",
]
