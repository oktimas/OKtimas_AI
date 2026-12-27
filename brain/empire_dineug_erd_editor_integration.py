"""Erd Editor integration for OKTIMAS (439 · dineug/erd-editor) — database.

Upstream : https://github.com/dineug/erd-editor
License  : MIT
Tier     : native-offline
Ops      : demo | db_plan | db_schema_check | db_budget

What OKTIMAS does with it: Design database schemas as ERDs in your browser, VS Code, JetBrains IDEs or Obsidian. Import SQL, DBML and GraphQL, export DDL and code, and let coding agents edit live over MCP. — database plans, schema checks and capacity budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'dineug/erd-editor', 'name': 'Erd Editor', 'license': 'MIT', 'domain': 'database', 'summary': 'Design database schemas as ERDs in your browser, VS Code, JetBrains IDEs or Obsidian. Import SQL, DBML and GraphQL, export DDL and code, and let coding agents edit live over MCP. — database plans, schema checks and capacity budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 439, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/dineug/erd-editor', 'stars': 1771, 'language': 'TypeScript', 'size_kb': 281550, 'default_branch': 'main', 'pushed_at': '2026-12-11T08:11:49Z', 'archived': False, 'w2': True, 'num': 10760}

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


def is_dineug_erd_editor_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def dineug_erd_editor_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def dineug_erd_editor_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def dineug_erd_editor_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def dineug_erd_editor_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_dineug_erd_editor_available", "dineug_erd_editor_get_info",
    "dineug_erd_editor_memory_add", "dineug_erd_editor_memory_search", "dineug_erd_editor_run",
]
