"""Aisw integration for OKTIMAS (6438/550) — agent-architecture.

Upstream : https://github.com/burakdede/aisw
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: AI Switcher (aisw) - Switch between multiple Claude Code, Codex CLI and Antigravity CLI accounts in one command. Named profile manager for AI coding agents.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6438, 'slug': 'burakdede/aisw', 'name': 'Aisw', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'AI Switcher (aisw) - Switch between multiple Claude Code, Codex CLI and Antigravity CLI accounts in one command. Named profile manager for AI coding agents.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_burakdede_aisw_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def burakdede_aisw_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def burakdede_aisw_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def burakdede_aisw_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def burakdede_aisw_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_burakdede_aisw_available",
    "burakdede_aisw_get_info",
    "burakdede_aisw_memory_add",
    "burakdede_aisw_memory_search",
    "burakdede_aisw_run",
]
