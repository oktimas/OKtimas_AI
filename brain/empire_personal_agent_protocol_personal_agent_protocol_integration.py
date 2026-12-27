"""Personal Agent Protocol integration for OKTIMAS (4772/550) — prompt-optimization.

Upstream : https://github.com/personal-agent-protocol/personal-agent-protocol
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Personal Agent Protocol, "poppy" for short.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4772, 'slug': 'personal-agent-protocol/personal-agent-protocol', 'name': 'Personal Agent Protocol', 'license': 'Apache-2.0', 'domain': 'prompt-optimization', 'summary': 'Personal Agent Protocol, "poppy" for short.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_personal_agent_protocol_personal_agent_protocol_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def personal_agent_protocol_personal_agent_protocol_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def personal_agent_protocol_personal_agent_protocol_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def personal_agent_protocol_personal_agent_protocol_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def personal_agent_protocol_personal_agent_protocol_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_personal_agent_protocol_personal_agent_protocol_available",
    "personal_agent_protocol_personal_agent_protocol_get_info",
    "personal_agent_protocol_personal_agent_protocol_memory_add",
    "personal_agent_protocol_personal_agent_protocol_memory_search",
    "personal_agent_protocol_personal_agent_protocol_run",
]
