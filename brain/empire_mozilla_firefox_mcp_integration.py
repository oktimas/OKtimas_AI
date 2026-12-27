"""Firefox MCP integration for OKTIMAS (3850/550) — agent-architecture.

Upstream : https://github.com/mozilla/firefox-mcp
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Model Context Protocol (MCP) server that lets AI agents browse the web and debug web pages with Firefox.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3850, 'slug': 'mozilla/firefox-mcp', 'name': 'Firefox MCP', 'license': 'NOASSERTION', 'domain': 'agent-architecture', 'summary': 'Model Context Protocol (MCP) server that lets AI agents browse the web and debug web pages with Firefox.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_mozilla_firefox_mcp_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mozilla_firefox_mcp_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mozilla_firefox_mcp_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mozilla_firefox_mcp_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mozilla_firefox_mcp_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mozilla_firefox_mcp_available",
    "mozilla_firefox_mcp_get_info",
    "mozilla_firefox_mcp_memory_add",
    "mozilla_firefox_mcp_memory_search",
    "mozilla_firefox_mcp_run",
]
