"""McPorter integration for OKTIMAS (2703/550) — mcp-host.

Upstream : https://github.com/openclaw/mcporter
License  : MIT
Tier     : native-offline
Ops      : demo | mcp_config | mcp_route | mcp_capability_check | mcp_gateway_plan

What OKTIMAS does with it: Call MCPs via TypeScript, masquerading as a simple TypeScript API, or package them as a CLI.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2703, 'slug': 'openclaw/mcporter', 'name': 'McPorter', 'license': 'MIT', 'domain': 'mcp-host', 'summary': 'Call MCPs via TypeScript, masquerading as a simple TypeScript API, or package them as a CLI.', 'extra_ops': ['mcp_config'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_openclaw_mcporter_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def openclaw_mcporter_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def openclaw_mcporter_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def openclaw_mcporter_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def openclaw_mcporter_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_openclaw_mcporter_available",
    "openclaw_mcporter_get_info",
    "openclaw_mcporter_memory_add",
    "openclaw_mcporter_memory_search",
    "openclaw_mcporter_run",
]
