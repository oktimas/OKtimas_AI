"""Claude Code My Workflow integration for OKTIMAS (420 · pedrohcgs/claude-code-my-workflow) — agent-skills.

Upstream : https://github.com/pedrohcgs/claude-code-my-workflow
License  : MIT
Tier     : native-offline
Ops      : demo | skill_plan | skill_manifest_check | skill_token_budget | skill_matrix

What OKTIMAS does with it: A ready-to-fork Claude Code template for academic research — papers, data analysis (R, Stata, Python), slides and teaching — with multi-agent review, enforced quality gates and replication… — agent-skill manifest checks, trigger planning and context budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'pedrohcgs/claude-code-my-workflow', 'name': 'Claude Code My Workflow', 'license': 'MIT', 'domain': 'agent-skills', 'summary': 'A ready-to-fork Claude Code template for academic research — papers, data analysis (R, Stata, Python), slides and teaching — with multi-agent review, enforced quality gates and replication… — agent-skill manifest checks, trigger planning and context budget.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 420, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/pedrohcgs/claude-code-my-workflow', 'stars': 1799, 'language': 'HTML', 'size_kb': 9981, 'default_branch': 'main', 'pushed_at': '2026-11-07T21:42:50Z', 'archived': False, 'w2': True, 'num': 10742}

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


def is_pedrohcgs_claude_code_my_workflow_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pedrohcgs_claude_code_my_workflow_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pedrohcgs_claude_code_my_workflow_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pedrohcgs_claude_code_my_workflow_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pedrohcgs_claude_code_my_workflow_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_pedrohcgs_claude_code_my_workflow_available", "pedrohcgs_claude_code_my_workflow_get_info",
    "pedrohcgs_claude_code_my_workflow_memory_add", "pedrohcgs_claude_code_my_workflow_memory_search", "pedrohcgs_claude_code_my_workflow_run",
]
