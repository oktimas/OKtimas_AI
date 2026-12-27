"""Agent Factory Docker API UI integration for OKTIMAS (5903/550) — memory.

Upstream : https://github.com/Ursa-Minor-Beta/agent-factory-docker-api-ui
License  : unverified
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: Agent Factory is an open-source studio for building, editing and chatting with AI agents. You build them from simple nodes: LLM calls, HTTP requests, JavaScript, memory and sub-agents. It runs locally with one docker-compose command, and…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5903, 'slug': 'Ursa-Minor-Beta/agent-factory-docker-api-ui', 'name': 'Agent Factory Docker API UI', 'license': 'unverified', 'domain': 'memory', 'summary': 'Agent Factory is an open-source studio for building, editing and chatting with AI agents. You build them from simple nodes: LLM calls, HTTP requests, JavaScript, memory and sub-agents. It runs locally with one docker-compose command, and…', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_ursa_minor_beta_agent_factory_docker_api_ui_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ursa_minor_beta_agent_factory_docker_api_ui_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ursa_minor_beta_agent_factory_docker_api_ui_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ursa_minor_beta_agent_factory_docker_api_ui_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ursa_minor_beta_agent_factory_docker_api_ui_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ursa_minor_beta_agent_factory_docker_api_ui_available",
    "ursa_minor_beta_agent_factory_docker_api_ui_get_info",
    "ursa_minor_beta_agent_factory_docker_api_ui_memory_add",
    "ursa_minor_beta_agent_factory_docker_api_ui_memory_search",
    "ursa_minor_beta_agent_factory_docker_api_ui_run",
]
