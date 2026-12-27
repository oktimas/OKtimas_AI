"""Codeg integration for OKTIMAS (2725/550) — multi-agent.

Upstream : https://github.com/spacering-net/codeg
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | agent_spec | role_plan | debate_round | consensus_check | turn_budget

What OKTIMAS does with it: Collaborative multi-agent AI coding workspace that aggregates sessions from Claude Code, Codex, OpenCode and others.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2725, 'slug': 'spacering-net/codeg', 'name': 'Codeg', 'license': 'Apache-2.0', 'domain': 'multi-agent', 'summary': 'Collaborative multi-agent AI coding workspace that aggregates sessions from Claude Code, Codex, OpenCode and others.', 'extra_ops': ['agent_spec'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_spacering_net_codeg_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def spacering_net_codeg_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def spacering_net_codeg_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def spacering_net_codeg_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def spacering_net_codeg_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_spacering_net_codeg_available",
    "spacering_net_codeg_get_info",
    "spacering_net_codeg_memory_add",
    "spacering_net_codeg_memory_search",
    "spacering_net_codeg_run",
]
