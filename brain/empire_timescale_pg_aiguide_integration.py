"""Pg Aiguide integration for OKTIMAS (341 · timescale/pg-aiguide) — mcp-server.

Upstream : https://github.com/timescale/pg-aiguide
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | mcp_tool_surface | mcp_risk_review | mcp_args_plan

What OKTIMAS does with it: MCP server and Claude plugin for Postgres skills and documentation. Helps AI coding tools generate better PostgreSQL code. — MCP tool surface, risk review and argument planning.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'timescale/pg-aiguide', 'name': 'Pg Aiguide', 'license': 'Apache-2.0', 'domain': 'mcp-server', 'summary': 'MCP server and Claude plugin for Postgres skills and documentation. Helps AI coding tools generate better PostgreSQL code. — MCP tool surface, risk review and argument planning.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache License 2.0', 'link_status': 'ok', 'user_num': 341, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/timescale/pg-aiguide', 'stars': 1897, 'language': 'Python', 'size_kb': 1205, 'default_branch': 'main', 'pushed_at': '2026-12-16T04:55:43Z', 'archived': False, 'w2': True, 'num': 10666}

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


def is_timescale_pg_aiguide_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def timescale_pg_aiguide_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def timescale_pg_aiguide_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def timescale_pg_aiguide_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def timescale_pg_aiguide_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_timescale_pg_aiguide_available", "timescale_pg_aiguide_get_info",
    "timescale_pg_aiguide_memory_add", "timescale_pg_aiguide_memory_search", "timescale_pg_aiguide_run",
]
