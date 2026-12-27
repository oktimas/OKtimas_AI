"""Coding Agent Session Search integration for OKTIMAS (3532/550) — rl-environment.

Upstream : https://github.com/Dicklesworthstone/coding_agent_session_search
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: Unified TUI and CLI to index and search your local coding agent session history across 30+ providers (Codex, Claude Code, Gemini, Cursor, Aider, Copilot, and more) into one searchable timeline. Hybrid search plus robot/JSON output for…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3532, 'slug': 'Dicklesworthstone/coding_agent_session_search', 'name': 'Coding Agent Session Search', 'license': 'NOASSERTION', 'domain': 'rl-environment', 'summary': 'Unified TUI and CLI to index and search your local coding agent session history across 30+ providers (Codex, Claude Code, Gemini, Cursor, Aider, Copilot, and more) into one searchable timeline. Hybrid search plus robot/JSON output for…', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_dicklesworthstone_coding_agent_session_search_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def dicklesworthstone_coding_agent_session_search_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def dicklesworthstone_coding_agent_session_search_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def dicklesworthstone_coding_agent_session_search_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def dicklesworthstone_coding_agent_session_search_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_dicklesworthstone_coding_agent_session_search_available",
    "dicklesworthstone_coding_agent_session_search_get_info",
    "dicklesworthstone_coding_agent_session_search_memory_add",
    "dicklesworthstone_coding_agent_session_search_memory_search",
    "dicklesworthstone_coding_agent_session_search_run",
]
