"""MCP Shrimp Task Manager integration for OKTIMAS (126 · cjo4m06/mcp-shrimp-task-manager) — mcp-server.

Upstream : https://github.com/cjo4m06/mcp-shrimp-task-manager
License  : MIT
Tier     : native-offline
Ops      : demo | mcp_tool_surface | mcp_risk_review | mcp_args_plan

What OKTIMAS does with it: Shrimp Task Manager is a task tool built for AI Agents, emphasizing chain-of-thought, reflection, and style consistency. It converts natural language into structured dev tasks with… — MCP tool surface, risk review and argument planning.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'cjo4m06/mcp-shrimp-task-manager', 'name': 'MCP Shrimp Task Manager', 'license': 'MIT', 'domain': 'mcp-server', 'summary': 'Shrimp Task Manager is a task tool built for AI Agents, emphasizing chain-of-thought, reflection, and style consistency. It converts natural language into structured dev tasks with… — MCP tool surface, risk review and argument planning.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 126, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/cjo4m06/mcp-shrimp-task-manager', 'stars': 2158, 'language': 'JavaScript', 'size_kb': 4293, 'default_branch': 'main', 'pushed_at': '2025-08-21T08:55:59Z', 'archived': False, 'w2': True, 'num': 10467}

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


def is_cjo4m06_mcp_shrimp_task_manager_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def cjo4m06_mcp_shrimp_task_manager_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def cjo4m06_mcp_shrimp_task_manager_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def cjo4m06_mcp_shrimp_task_manager_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def cjo4m06_mcp_shrimp_task_manager_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_cjo4m06_mcp_shrimp_task_manager_available", "cjo4m06_mcp_shrimp_task_manager_get_info",
    "cjo4m06_mcp_shrimp_task_manager_memory_add", "cjo4m06_mcp_shrimp_task_manager_memory_search", "cjo4m06_mcp_shrimp_task_manager_run",
]
