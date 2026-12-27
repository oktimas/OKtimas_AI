"""Hermes Browser Extension integration for OKTIMAS (298 · abundantbeing/hermes-browser-extension) — browser-automation.

Upstream : https://github.com/abundantbeing/hermes-browser-extension
License  : MIT
Tier     : native-offline
Ops      : demo | automation_plan | stealth_check | session_budget | browser_plan | selector_check | browser_budget

What OKTIMAS does with it: Browser-native side panel for Hermes Agent — connect web context to your local Hermes runtime. — browser run plans, selector checks and session budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'abundantbeing/hermes-browser-extension', 'name': 'Hermes Browser Extension', 'license': 'MIT', 'domain': 'browser-automation', 'summary': 'Browser-native side panel for Hermes Agent — connect web context to your local Hermes runtime. — browser run plans, selector checks and session budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 298, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/abundantbeing/hermes-browser-extension', 'stars': 1947, 'language': 'JavaScript', 'size_kb': 333905, 'default_branch': 'main', 'pushed_at': '2026-12-19T22:45:57Z', 'archived': False, 'w2': True, 'num': 10626}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_abundantbeing_hermes_browser_extension_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def abundantbeing_hermes_browser_extension_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def abundantbeing_hermes_browser_extension_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def abundantbeing_hermes_browser_extension_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def abundantbeing_hermes_browser_extension_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_abundantbeing_hermes_browser_extension_available", "abundantbeing_hermes_browser_extension_get_info",
    "abundantbeing_hermes_browser_extension_memory_add", "abundantbeing_hermes_browser_extension_memory_search", "abundantbeing_hermes_browser_extension_run",
]
