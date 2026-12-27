"""agent-native integration for OKTIMAS (9578/550) — web-framework.

Upstream : https://github.com/BuilderIO/agent-native
License  : MIT
Tier     : native-offline
Ops      : demo | web_plan | route_check | web_budget

What OKTIMAS does with it: Agent-native (BuilderIO) — native planning, validation and estimation over the public contract.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9578, 'slug': 'BuilderIO/agent-native', 'name': 'agent-native', 'license': 'MIT', 'domain': 'web-framework', 'summary': 'Agent-native (BuilderIO) — native planning, validation and estimation over the public contract.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_builderio_agent_native_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def builderio_agent_native_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def builderio_agent_native_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def builderio_agent_native_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def builderio_agent_native_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_builderio_agent_native_available",
    "builderio_agent_native_get_info",
    "builderio_agent_native_memory_add",
    "builderio_agent_native_memory_search",
    "builderio_agent_native_run",
]
