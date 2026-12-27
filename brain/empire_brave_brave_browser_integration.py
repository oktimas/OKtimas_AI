"""Brave Browser integration for OKTIMAS (1770/550) — web-browser.

Upstream : https://github.com/brave/brave-browser
License  : MPL-2.0
Tier     : native-offline
Ops      : demo | browser_profile | browser_privacy_check | engine_budget

What OKTIMAS does with it: Privacy-focused Chromium-based browser.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1770, 'slug': 'brave/brave-browser', 'name': 'Brave Browser', 'license': 'MPL-2.0', 'domain': 'web-browser', 'summary': 'Privacy-focused Chromium-based browser.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MPL-2.0 (read from LICENSE)'}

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


def is_brave_brave_browser_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def brave_brave_browser_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def brave_brave_browser_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def brave_brave_browser_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def brave_brave_browser_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_brave_brave_browser_available",
    "brave_brave_browser_get_info",
    "brave_brave_browser_memory_add",
    "brave_brave_browser_memory_search",
    "brave_brave_browser_run",
]
