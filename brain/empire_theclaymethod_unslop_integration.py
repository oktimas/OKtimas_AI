"""Unslop integration for OKTIMAS (3526/550) — prompt-optimization.

Upstream : https://github.com/theclaymethod/unslop
License  : unverified
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: An agent skill to de-AI your writing.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3526, 'slug': 'theclaymethod/unslop', 'name': 'Unslop', 'license': 'unverified', 'domain': 'prompt-optimization', 'summary': 'An agent skill to de-AI your writing.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_theclaymethod_unslop_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def theclaymethod_unslop_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def theclaymethod_unslop_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def theclaymethod_unslop_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def theclaymethod_unslop_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_theclaymethod_unslop_available",
    "theclaymethod_unslop_get_info",
    "theclaymethod_unslop_memory_add",
    "theclaymethod_unslop_memory_search",
    "theclaymethod_unslop_run",
]
