"""OpenClaw Bot Review integration for OKTIMAS (227 · xmanrui/OpenClaw-bot-review) — dashboard-app.

Upstream : https://github.com/xmanrui/OpenClaw-bot-review
License  : MIT
Tier     : native-offline
Ops      : demo | dashboard_plan | callback_check | dashboard_budget

What OKTIMAS does with it: A lightweight web dashboard for viewing all your OpenClaw Bots/Agents/Models/Sessions status at a glance. — dashboard plans, callback checks and budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'xmanrui/OpenClaw-bot-review', 'name': 'OpenClaw Bot Review', 'license': 'MIT', 'domain': 'dashboard-app', 'summary': 'A lightweight web dashboard for viewing all your OpenClaw Bots/Agents/Models/Sessions status at a glance. — dashboard plans, callback checks and budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 227, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/xmanrui/OpenClaw-bot-review', 'stars': 2021, 'language': 'TypeScript', 'size_kb': 19907, 'default_branch': 'main', 'pushed_at': '2026-07-18T06:13:51Z', 'archived': False, 'w2': True, 'num': 10558}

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


def is_xmanrui_openclaw_bot_review_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def xmanrui_openclaw_bot_review_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def xmanrui_openclaw_bot_review_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def xmanrui_openclaw_bot_review_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def xmanrui_openclaw_bot_review_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_xmanrui_openclaw_bot_review_available", "xmanrui_openclaw_bot_review_get_info",
    "xmanrui_openclaw_bot_review_memory_add", "xmanrui_openclaw_bot_review_memory_search", "xmanrui_openclaw_bot_review_run",
]
