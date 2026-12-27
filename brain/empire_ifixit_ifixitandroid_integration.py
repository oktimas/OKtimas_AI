"""iFixit Android integration for OKTIMAS (2386/550) — civic-tech.

Upstream : https://github.com/ifixit/ifixitandroid
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | civic_plan | participation_check | community_budget

What OKTIMAS does with it: Repair guides app for Android.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2386, 'slug': 'ifixit/ifixitandroid', 'name': 'iFixit Android', 'license': 'GPL-3.0', 'domain': 'civic-tech', 'summary': 'Repair guides app for Android.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU General Public License v3.0'}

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


def is_ifixit_ifixitandroid_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ifixit_ifixitandroid_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ifixit_ifixitandroid_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ifixit_ifixitandroid_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ifixit_ifixitandroid_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ifixit_ifixitandroid_available",
    "ifixit_ifixitandroid_get_info",
    "ifixit_ifixitandroid_memory_add",
    "ifixit_ifixitandroid_memory_search",
    "ifixit_ifixitandroid_run",
]
