"""Agent Device integration for OKTIMAS (2644/550) — mobile-framework.

Upstream : https://github.com/callstack/agent-device
License  : MIT
Tier     : native-offline
Ops      : demo | agent_spec | mobileapp_plan | platform_check | mobileapp_budget

What OKTIMAS does with it: Open-source device layer for AI coding agents: CLI, MCP server and typed API to control devices.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2644, 'slug': 'callstack/agent-device', 'name': 'Agent Device', 'license': 'MIT', 'domain': 'mobile-framework', 'summary': 'Open-source device layer for AI coding agents: CLI, MCP server and typed API to control devices.', 'extra_ops': ['agent_spec'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_callstack_agent_device_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def callstack_agent_device_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def callstack_agent_device_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def callstack_agent_device_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def callstack_agent_device_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_callstack_agent_device_available",
    "callstack_agent_device_get_info",
    "callstack_agent_device_memory_add",
    "callstack_agent_device_memory_search",
    "callstack_agent_device_run",
]
