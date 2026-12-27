"""Openclaw Claude Bridge integration for OKTIMAS (7001/550) — agent-architecture.

Upstream : https://github.com/shinglokto/openclaw-claude-bridge
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: HTTP bridge powering OpenClaw's AI agents via Claude Code CLI — manages persistent sessions, auto-resume, extended thinking, and provides a real-time React dashboard with per-agent cost tracking. Exposes an OpenAI-compatible API.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7001, 'slug': 'shinglokto/openclaw-claude-bridge', 'name': 'Openclaw Claude Bridge', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': "HTTP bridge powering OpenClaw's AI agents via Claude Code CLI — manages persistent sessions, auto-resume, extended thinking, and provides a real-time React dashboard with per-agent cost tracking. Exposes an OpenAI-compatible API.", 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_shinglokto_openclaw_claude_bridge_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def shinglokto_openclaw_claude_bridge_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def shinglokto_openclaw_claude_bridge_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def shinglokto_openclaw_claude_bridge_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def shinglokto_openclaw_claude_bridge_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_shinglokto_openclaw_claude_bridge_available",
    "shinglokto_openclaw_claude_bridge_get_info",
    "shinglokto_openclaw_claude_bridge_memory_add",
    "shinglokto_openclaw_claude_bridge_memory_search",
    "shinglokto_openclaw_claude_bridge_run",
]
