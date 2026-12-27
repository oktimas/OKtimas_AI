"""sphere integration for OKTIMAS (9486/550) — mcp-server.

Upstream : https://github.com/unicity-sphere/sphere
License  : unverified
Tier     : native-offline
Ops      : demo | mcp_tool_surface | mcp_risk_review | mcp_args_plan

What OKTIMAS does with it: Sphere (unicity-sphere) — MCP server scoping, tool catalogue and transport planning.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9486, 'slug': 'unicity-sphere/sphere', 'name': 'sphere', 'license': 'unverified', 'domain': 'mcp-server', 'summary': 'Sphere (unicity-sphere) — MCP server scoping, tool catalogue and transport planning.', 'link_status': 'unknown', 'license_verified': False, 'license_detail': 'no licence metadata and no LICENSE file'}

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


def is_unicity_sphere_sphere_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def unicity_sphere_sphere_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def unicity_sphere_sphere_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def unicity_sphere_sphere_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def unicity_sphere_sphere_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_unicity_sphere_sphere_available",
    "unicity_sphere_sphere_get_info",
    "unicity_sphere_sphere_memory_add",
    "unicity_sphere_sphere_memory_search",
    "unicity_sphere_sphere_run",
]
