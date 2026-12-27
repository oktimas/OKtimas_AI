"""ShardBrowser integration for OKTIMAS (239 · ProxyShard/ShardBrowser) — browser-automation.

Upstream : https://github.com/ProxyShard/ShardBrowser
License  : MIT
Tier     : native-offline
Ops      : demo | automation_plan | stealth_check | session_budget | browser_plan | selector_check | browser_budget

What OKTIMAS does with it: Free, open-source anti-detect browser launcher for web scraping and multi-accounting. By the ShardX team (formerly ProxyShard). Engine-level fingerprint spoofing in Chromium 158 (WebGL /… — browser run plans, selector checks and session budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'ProxyShard/ShardBrowser', 'name': 'ShardBrowser', 'license': 'MIT', 'domain': 'browser-automation', 'summary': 'Free, open-source anti-detect browser launcher for web scraping and multi-accounting. By the ShardX team (formerly ProxyShard). Engine-level fingerprint spoofing in Chromium 158 (WebGL /… — browser run plans, selector checks and session budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 239, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/ProxyShard/ShardBrowser', 'stars': 2033, 'language': 'TypeScript', 'size_kb': 15660, 'default_branch': 'main', 'pushed_at': '2026-12-10T11:58:43Z', 'archived': False, 'w2': True, 'num': 10570}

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


def is_proxyshard_shardbrowser_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def proxyshard_shardbrowser_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def proxyshard_shardbrowser_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def proxyshard_shardbrowser_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def proxyshard_shardbrowser_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_proxyshard_shardbrowser_available", "proxyshard_shardbrowser_get_info",
    "proxyshard_shardbrowser_memory_add", "proxyshard_shardbrowser_memory_search", "proxyshard_shardbrowser_run",
]
