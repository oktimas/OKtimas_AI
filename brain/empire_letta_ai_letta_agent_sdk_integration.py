"""Letta Agent SDK integration for OKTIMAS (4719/550) — memory.

Upstream : https://github.com/letta-ai/letta-agent-sdk
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: The Letta Agent SDK is the SDK for stateful agents. Each agent has its own identity and long-term memory, and keeps both across conversations, models, and the computers it runs on.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4719, 'slug': 'letta-ai/letta-agent-sdk', 'name': 'Letta Agent SDK', 'license': 'Apache-2.0', 'domain': 'memory', 'summary': 'The Letta Agent SDK is the SDK for stateful agents. Each agent has its own identity and long-term memory, and keeps both across conversations, models, and the computers it runs on.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_letta_ai_letta_agent_sdk_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def letta_ai_letta_agent_sdk_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def letta_ai_letta_agent_sdk_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def letta_ai_letta_agent_sdk_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def letta_ai_letta_agent_sdk_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_letta_ai_letta_agent_sdk_available",
    "letta_ai_letta_agent_sdk_get_info",
    "letta_ai_letta_agent_sdk_memory_add",
    "letta_ai_letta_agent_sdk_memory_search",
    "letta_ai_letta_agent_sdk_run",
]
