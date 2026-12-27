"""LivePortrait integration for OKTIMAS (1475/550) — talking-head.

Upstream : https://github.com/KwaiVGI/LivePortrait
License  : MIT
Tier     : native-offline
Ops      : demo | portrait_plan | talking_head_plan | lip_sync_plan

What OKTIMAS does with it: Efficient portrait animation driven by motion and audio.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1475, 'slug': 'KwaiVGI/LivePortrait', 'name': 'LivePortrait', 'license': 'MIT', 'domain': 'talking-head', 'summary': 'Efficient portrait animation driven by motion and audio.', 'extra_ops': ['portrait_plan', 'talking_head_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_kwaivgi_liveportrait_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def kwaivgi_liveportrait_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def kwaivgi_liveportrait_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def kwaivgi_liveportrait_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def kwaivgi_liveportrait_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_kwaivgi_liveportrait_available",
    "kwaivgi_liveportrait_get_info",
    "kwaivgi_liveportrait_memory_add",
    "kwaivgi_liveportrait_memory_search",
    "kwaivgi_liveportrait_run",
]
