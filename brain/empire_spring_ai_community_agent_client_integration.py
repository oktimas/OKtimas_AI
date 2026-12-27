"""Agent Client integration for OKTIMAS (5695/550) — world-model.

Upstream : https://github.com/spring-ai-community/agent-client
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | rollout | mcts | compare

What OKTIMAS does with it: No longer maintained — active development moved to https://github.com/markpollack/agent-client.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5695, 'slug': 'spring-ai-community/agent-client', 'name': 'Agent Client', 'license': 'NOASSERTION', 'domain': 'world-model', 'summary': 'No longer maintained — active development moved to https://github.com/markpollack/agent-client.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_spring_ai_community_agent_client_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def spring_ai_community_agent_client_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def spring_ai_community_agent_client_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def spring_ai_community_agent_client_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def spring_ai_community_agent_client_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_spring_ai_community_agent_client_available",
    "spring_ai_community_agent_client_get_info",
    "spring_ai_community_agent_client_memory_add",
    "spring_ai_community_agent_client_memory_search",
    "spring_ai_community_agent_client_run",
]
