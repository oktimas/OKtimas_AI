"""Coop Anything integration for OKTIMAS (16 · cranebeaker/coop-anything) — browser-automation.

Upstream : https://github.com/cranebeaker/coop-anything
License  : MIT
Tier     : native-offline
Ops      : demo | automation_plan | stealth_check | session_budget | browser_plan | selector_check | browser_budget

What OKTIMAS does with it: Co-op Anything: point your AI agent at any single-player game and play it with friends (online and/or splitscreen!). MCP server and playbook to let you reverse engineer, fix, test, ship… — browser run plans, selector checks and session budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'cranebeaker/coop-anything', 'name': 'Coop Anything', 'license': 'MIT', 'domain': 'browser-automation', 'summary': 'Co-op Anything: point your AI agent at any single-player game and play it with friends (online and/or splitscreen!). MCP server and playbook to let you reverse engineer, fix, test, ship… — browser run plans, selector checks and session budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 16, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/cranebeaker/coop-anything', 'stars': 2353, 'language': 'Python', 'size_kb': 7749, 'default_branch': 'main', 'pushed_at': '2026-12-14T16:40:12Z', 'archived': False, 'w2': True, 'num': 10366}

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


def is_cranebeaker_coop_anything_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def cranebeaker_coop_anything_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def cranebeaker_coop_anything_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def cranebeaker_coop_anything_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def cranebeaker_coop_anything_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_cranebeaker_coop_anything_available", "cranebeaker_coop_anything_get_info",
    "cranebeaker_coop_anything_memory_add", "cranebeaker_coop_anything_memory_search", "cranebeaker_coop_anything_run",
]
