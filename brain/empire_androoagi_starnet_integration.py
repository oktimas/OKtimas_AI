"""Starnet integration for OKTIMAS (189 · androoAGI/starnet) — desktop-app.

Upstream : https://github.com/androoAGI/starnet
License  : MIT
Tier     : native-offline
Ops      : demo | desktop_plan | bundle_plan | sign_plan | runtime_budget

What OKTIMAS does with it: A living pixel-art station where real AI agents do real work. Local-first desktop agent harness - bring your own key, watch your crew actually run. — desktop plans, bundle plans and runtime budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'androoAGI/starnet', 'name': 'Starnet', 'license': 'MIT', 'domain': 'desktop-app', 'summary': 'A living pixel-art station where real AI agents do real work. Local-first desktop agent harness - bring your own key, watch your crew actually run. — desktop plans, bundle plans and runtime budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 189, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/androoAGI/starnet', 'stars': 2104, 'language': 'JavaScript', 'size_kb': 2080495, 'default_branch': 'feat/harness-backend', 'pushed_at': '2026-12-09T05:57:33Z', 'archived': False, 'w2': True, 'num': 10522}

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


def is_androoagi_starnet_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def androoagi_starnet_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def androoagi_starnet_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def androoagi_starnet_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def androoagi_starnet_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_androoagi_starnet_available", "androoagi_starnet_get_info",
    "androoagi_starnet_memory_add", "androoagi_starnet_memory_search", "androoagi_starnet_run",
]
