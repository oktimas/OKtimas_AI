"""Claude Code Sub Agents integration for OKTIMAS (6380/550) — agent-society.

Upstream : https://github.com/dl-ezo/claude-code-sub-agents
License  : unverified
Tier     : native-offline
Ops      : demo | plan | score | vote | episode_stats

What OKTIMAS does with it: A complete collection of 35 specialized sub-agents for Claude Code that enable end-to-end software development automation.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6380, 'slug': 'dl-ezo/claude-code-sub-agents', 'name': 'Claude Code Sub Agents', 'license': 'unverified', 'domain': 'agent-society', 'summary': 'A complete collection of 35 specialized sub-agents for Claude Code that enable end-to-end software development automation.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_dl_ezo_claude_code_sub_agents_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def dl_ezo_claude_code_sub_agents_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def dl_ezo_claude_code_sub_agents_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def dl_ezo_claude_code_sub_agents_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def dl_ezo_claude_code_sub_agents_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_dl_ezo_claude_code_sub_agents_available",
    "dl_ezo_claude_code_sub_agents_get_info",
    "dl_ezo_claude_code_sub_agents_memory_add",
    "dl_ezo_claude_code_sub_agents_memory_search",
    "dl_ezo_claude_code_sub_agents_run",
]
