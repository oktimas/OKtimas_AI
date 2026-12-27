"""bun integration for OKTIMAS (614/550) — general.

Upstream : https://github.com/oven-sh/bun
License  : unverified
Tier     : native-offline
Ops      : demo | plan | score | compress

What OKTIMAS does with it: Bun - fast JS runtime/toolkit: OKTIMAS gets runtime planning, config review and scoring with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 614, 'slug': 'oven-sh/bun', 'name': 'bun', 'license': 'unverified', 'domain': 'general', 'summary': 'Bun - fast JS runtime/toolkit: OKTIMAS gets runtime planning, config review and scoring with memory.', 'link_status': 'unchecked', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_oven_sh_bun_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def oven_sh_bun_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def oven_sh_bun_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def oven_sh_bun_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def oven_sh_bun_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_oven_sh_bun_available",
    "oven_sh_bun_get_info",
    "oven_sh_bun_memory_add",
    "oven_sh_bun_memory_search",
    "oven_sh_bun_run",
]
