"""Google Surf MCP integration for OKTIMAS (10258/550) — rag-graph.

Upstream : https://github.com/HarimxChoi/google-surf-mcp
License  : MIT
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: Turn Google Search, Papers, and Codebases into an Automatic Local Knowledge Graph for AI Agents.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10258, 'slug': 'HarimxChoi/google-surf-mcp', 'name': 'Google Surf MCP', 'license': 'MIT', 'domain': 'rag-graph', 'summary': 'Turn Google Search, Papers, and Codebases into an Automatic Local Knowledge Graph for AI Agents.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_harimxchoi_google_surf_mcp_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def harimxchoi_google_surf_mcp_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def harimxchoi_google_surf_mcp_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def harimxchoi_google_surf_mcp_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def harimxchoi_google_surf_mcp_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_harimxchoi_google_surf_mcp_available",
    "harimxchoi_google_surf_mcp_get_info",
    "harimxchoi_google_surf_mcp_memory_add",
    "harimxchoi_google_surf_mcp_memory_search",
    "harimxchoi_google_surf_mcp_run",
]
