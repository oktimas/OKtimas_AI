"""Jdocmunch MCP integration for OKTIMAS (6551/550) — rag-graph.

Upstream : https://github.com/jgravelle/jdocmunch-mcp
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: Documentation retrieval for AI agents: fetch the section you need, not the whole doc. Markdown, RST, AsciiDoc, Jupyter, HTML, OpenAPI and more. Runs locally, works with Claude Code and any MCP client. Free for non-commercial use…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6551, 'slug': 'jgravelle/jdocmunch-mcp', 'name': 'Jdocmunch MCP', 'license': 'NOASSERTION', 'domain': 'rag-graph', 'summary': 'Documentation retrieval for AI agents: fetch the section you need, not the whole doc. Markdown, RST, AsciiDoc, Jupyter, HTML, OpenAPI and more. Runs locally, works with Claude Code and any MCP client. Free for non-commercial use…', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_jgravelle_jdocmunch_mcp_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jgravelle_jdocmunch_mcp_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jgravelle_jdocmunch_mcp_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jgravelle_jdocmunch_mcp_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jgravelle_jdocmunch_mcp_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jgravelle_jdocmunch_mcp_available",
    "jgravelle_jdocmunch_mcp_get_info",
    "jgravelle_jdocmunch_mcp_memory_add",
    "jgravelle_jdocmunch_mcp_memory_search",
    "jgravelle_jdocmunch_mcp_run",
]
