"""Python AI Agent Frameworks Demos integration for OKTIMAS (10695/550) — agent-society.

Upstream : https://github.com/Azure-Samples/python-ai-agent-frameworks-demos
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | episode_stats

What OKTIMAS does with it: A repository of examples using Python AI Agent frameworks that work with GitHub Models and Azure OpenAI.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10695, 'slug': 'Azure-Samples/python-ai-agent-frameworks-demos', 'name': 'Python AI Agent Frameworks Demos', 'license': 'MIT', 'domain': 'agent-society', 'summary': 'A repository of examples using Python AI Agent frameworks that work with GitHub Models and Azure OpenAI.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_azure_samples_python_ai_agent_frameworks_demos_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def azure_samples_python_ai_agent_frameworks_demos_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def azure_samples_python_ai_agent_frameworks_demos_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def azure_samples_python_ai_agent_frameworks_demos_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def azure_samples_python_ai_agent_frameworks_demos_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_azure_samples_python_ai_agent_frameworks_demos_available",
    "azure_samples_python_ai_agent_frameworks_demos_get_info",
    "azure_samples_python_ai_agent_frameworks_demos_memory_add",
    "azure_samples_python_ai_agent_frameworks_demos_memory_search",
    "azure_samples_python_ai_agent_frameworks_demos_run",
]
