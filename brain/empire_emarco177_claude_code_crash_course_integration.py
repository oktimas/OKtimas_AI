"""Claude Code Crash Course integration for OKTIMAS (6094/550) — agent-society.

Upstream : https://github.com/emarco177/claude-code-crash-course
License  : unverified
Tier     : native-offline
Ops      : demo | plan | score | vote | episode_stats

What OKTIMAS does with it: Hands-on crash course for Claude Code with branch-based projects on MCP, subagents, hooks, and automation.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6094, 'slug': 'emarco177/claude-code-crash-course', 'name': 'Claude Code Crash Course', 'license': 'unverified', 'domain': 'agent-society', 'summary': 'Hands-on crash course for Claude Code with branch-based projects on MCP, subagents, hooks, and automation.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_emarco177_claude_code_crash_course_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def emarco177_claude_code_crash_course_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def emarco177_claude_code_crash_course_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def emarco177_claude_code_crash_course_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def emarco177_claude_code_crash_course_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_emarco177_claude_code_crash_course_available",
    "emarco177_claude_code_crash_course_get_info",
    "emarco177_claude_code_crash_course_memory_add",
    "emarco177_claude_code_crash_course_memory_search",
    "emarco177_claude_code_crash_course_run",
]
