"""Claude Task Master integration for OKTIMAS (1230/550) — agent-workflow.

Upstream : https://github.com/eyaltoledano/claude-task-master
License  : MIT
Tier     : native-offline
Ops      : demo | spec_plan | iteration_plan | acceptance_check | agent_cost_plan

What OKTIMAS does with it: Breaks a project into a task graph with dependencies, priorities and per-task context files.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1230, 'slug': 'eyaltoledano/claude-task-master', 'name': 'Claude Task Master', 'license': 'MIT', 'domain': 'agent-workflow', 'summary': 'Breaks a project into a task graph with dependencies, priorities and per-task context files.', 'extra_ops': ['spec_plan', 'iteration_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_eyaltoledano_claude_task_master_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def eyaltoledano_claude_task_master_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def eyaltoledano_claude_task_master_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def eyaltoledano_claude_task_master_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def eyaltoledano_claude_task_master_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_eyaltoledano_claude_task_master_available",
    "eyaltoledano_claude_task_master_get_info",
    "eyaltoledano_claude_task_master_memory_add",
    "eyaltoledano_claude_task_master_memory_search",
    "eyaltoledano_claude_task_master_run",
]
