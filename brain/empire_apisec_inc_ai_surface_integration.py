"""AI Surface integration for OKTIMAS (6255/550) — agent-architecture.

Upstream : https://github.com/apisec-inc/AI-Surface
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: npm audit for your AI agents and MCP servers. Runs inside Claude Code, Cursor and CI; flags agents that can move money or delete data with no human in the loop; confirms the fix; shares the report as a link. Free, open source, offline.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6255, 'slug': 'apisec-inc/AI-Surface', 'name': 'AI Surface', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'npm audit for your AI agents and MCP servers. Runs inside Claude Code, Cursor and CI; flags agents that can move money or delete data with no human in the loop; confirms the fix; shares the report as a link. Free, open source, offline.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_apisec_inc_ai_surface_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def apisec_inc_ai_surface_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def apisec_inc_ai_surface_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def apisec_inc_ai_surface_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def apisec_inc_ai_surface_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_apisec_inc_ai_surface_available",
    "apisec_inc_ai_surface_get_info",
    "apisec_inc_ai_surface_memory_add",
    "apisec_inc_ai_surface_memory_search",
    "apisec_inc_ai_surface_run",
]
