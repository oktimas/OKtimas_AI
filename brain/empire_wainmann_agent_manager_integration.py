"""Agent Manager integration for OKTIMAS (3604/550) — agent-society.

Upstream : https://github.com/wainmann/agent-manager
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | plan | score | vote | episode_stats

What OKTIMAS does with it: Terminal session manager and multiplexer for AI coding agents. Run Claude Code, Codex, OpenCode, Gemini CLI and more side by side on your existing subscriptions. Agents can hand work to each other, with live status, git worktrees and diff…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3604, 'slug': 'wainmann/agent-manager', 'name': 'Agent Manager', 'license': 'Apache-2.0', 'domain': 'agent-society', 'summary': 'Terminal session manager and multiplexer for AI coding agents. Run Claude Code, Codex, OpenCode, Gemini CLI and more side by side on your existing subscriptions. Agents can hand work to each other, with live status, git worktrees and diff…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_wainmann_agent_manager_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def wainmann_agent_manager_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def wainmann_agent_manager_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def wainmann_agent_manager_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def wainmann_agent_manager_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_wainmann_agent_manager_available",
    "wainmann_agent_manager_get_info",
    "wainmann_agent_manager_memory_add",
    "wainmann_agent_manager_memory_search",
    "wainmann_agent_manager_run",
]
