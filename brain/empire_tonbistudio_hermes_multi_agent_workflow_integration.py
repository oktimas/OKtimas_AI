"""Hermes Multi Agent Workflow integration for OKTIMAS (12366/550) — agent-society.

Upstream : https://github.com/tonbistudio/hermes-multi-agent-workflow
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | episode_stats

What OKTIMAS does with it: Native adapter for tonbistudio/hermes-multi-agent-workflow.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 12366, 'slug': 'tonbistudio/hermes-multi-agent-workflow', 'name': 'Hermes Multi Agent Workflow', 'license': 'MIT', 'domain': 'agent-society', 'summary': 'Native adapter for tonbistudio/hermes-multi-agent-workflow.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_tonbistudio_hermes_multi_agent_workflow_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tonbistudio_hermes_multi_agent_workflow_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tonbistudio_hermes_multi_agent_workflow_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tonbistudio_hermes_multi_agent_workflow_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tonbistudio_hermes_multi_agent_workflow_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_tonbistudio_hermes_multi_agent_workflow_available",
    "tonbistudio_hermes_multi_agent_workflow_get_info",
    "tonbistudio_hermes_multi_agent_workflow_memory_add",
    "tonbistudio_hermes_multi_agent_workflow_memory_search",
    "tonbistudio_hermes_multi_agent_workflow_run",
]
