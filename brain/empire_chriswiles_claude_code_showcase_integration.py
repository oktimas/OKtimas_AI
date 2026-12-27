"""Claude Code Showcase integration for OKTIMAS (2602/550) — agent-harness.

Upstream : https://github.com/ChrisWiles/claude-code-showcase
License  : unverified
Tier     : native-offline
Ops      : demo | context_budget_plan | repo_map | patch_plan | agent_cost_plan

What OKTIMAS does with it: Reference showcase of Claude Code configuration: agents, skills, hooks and workflows.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2602, 'slug': 'ChrisWiles/claude-code-showcase', 'name': 'Claude Code Showcase', 'license': 'unverified', 'domain': 'agent-harness', 'summary': 'Reference showcase of Claude Code configuration: agents, skills, hooks and workflows.', 'extra_ops': ['context_budget_plan', 'repo_map'], 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_chriswiles_claude_code_showcase_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def chriswiles_claude_code_showcase_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def chriswiles_claude_code_showcase_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def chriswiles_claude_code_showcase_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def chriswiles_claude_code_showcase_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_chriswiles_claude_code_showcase_available",
    "chriswiles_claude_code_showcase_get_info",
    "chriswiles_claude_code_showcase_memory_add",
    "chriswiles_claude_code_showcase_memory_search",
    "chriswiles_claude_code_showcase_run",
]
