"""xwiki-platform integration for OKTIMAS (4296/550) — wiki.

Upstream : https://github.com/xwiki/xwiki-platform
License  : LGPL-2.1
Tier     : native-offline
Ops      : demo | wiki_plan | markup_check | wiki_budget

What OKTIMAS does with it: xwiki-platform (xwiki) — wiki content plans, markup checks and page/storage budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4296, 'slug': 'xwiki/xwiki-platform', 'name': 'xwiki-platform', 'license': 'LGPL-2.1', 'domain': 'wiki', 'summary': 'xwiki-platform (xwiki) — wiki content plans, markup checks and page/storage budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'LGPL-2.1 (read from LICENSE)'}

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


def is_xwiki_xwiki_platform_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def xwiki_xwiki_platform_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def xwiki_xwiki_platform_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def xwiki_xwiki_platform_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def xwiki_xwiki_platform_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_xwiki_xwiki_platform_available",
    "xwiki_xwiki_platform_get_info",
    "xwiki_xwiki_platform_memory_add",
    "xwiki_xwiki_platform_memory_search",
    "xwiki_xwiki_platform_run",
]
