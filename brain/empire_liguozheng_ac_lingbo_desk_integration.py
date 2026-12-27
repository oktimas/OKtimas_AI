"""Lingbo Desk integration for OKTIMAS (4782/550) — prompt-optimization.

Upstream : https://github.com/liguozheng-ac/Lingbo-Desk
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: A Windows desktop voice agent with real-time conversation, a Live2D avatar, and background tasks for files, Office documents, and the web.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4782, 'slug': 'liguozheng-ac/Lingbo-Desk', 'name': 'Lingbo Desk', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'A Windows desktop voice agent with real-time conversation, a Live2D avatar, and background tasks for files, Office documents, and the web.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_liguozheng_ac_lingbo_desk_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def liguozheng_ac_lingbo_desk_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def liguozheng_ac_lingbo_desk_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def liguozheng_ac_lingbo_desk_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def liguozheng_ac_lingbo_desk_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_liguozheng_ac_lingbo_desk_available",
    "liguozheng_ac_lingbo_desk_get_info",
    "liguozheng_ac_lingbo_desk_memory_add",
    "liguozheng_ac_lingbo_desk_memory_search",
    "liguozheng_ac_lingbo_desk_run",
]
