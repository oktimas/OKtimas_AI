"""Health Agent Environment integration for OKTIMAS (10088/550) — benchmark.

Upstream : https://github.com/thetahealth/Health-Agent-Environment
License  : MIT
Tier     : native-offline
Ops      : demo | grade | report | needle | normalize

What OKTIMAS does with it: Synthetic patients whose true state is known, 300 questions for health agents, and an open clinical graph with a source for every statement.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10088, 'slug': 'thetahealth/Health-Agent-Environment', 'name': 'Health Agent Environment', 'license': 'MIT', 'domain': 'benchmark', 'summary': 'Synthetic patients whose true state is known, 300 questions for health agents, and an open clinical graph with a source for every statement.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_thetahealth_health_agent_environment_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def thetahealth_health_agent_environment_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def thetahealth_health_agent_environment_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def thetahealth_health_agent_environment_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def thetahealth_health_agent_environment_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_thetahealth_health_agent_environment_available",
    "thetahealth_health_agent_environment_get_info",
    "thetahealth_health_agent_environment_memory_add",
    "thetahealth_health_agent_environment_memory_search",
    "thetahealth_health_agent_environment_run",
]
