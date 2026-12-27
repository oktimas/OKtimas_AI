"""Folio integration for OKTIMAS (4779/550) — memory.

Upstream : https://github.com/evergreen-it-dev/folio
License  : MIT
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: AI wiki and a shared second brain for people and AI agents: an open-source, self-hosted alternative to Notion and Confluence. An LLM wiki in Git that agents read and write over MCP, with real-time editing, data tables, whiteboards and…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4779, 'slug': 'evergreen-it-dev/folio', 'name': 'Folio', 'license': 'MIT', 'domain': 'memory', 'summary': 'AI wiki and a shared second brain for people and AI agents: an open-source, self-hosted alternative to Notion and Confluence. An LLM wiki in Git that agents read and write over MCP, with real-time editing, data tables, whiteboards and…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_evergreen_it_dev_folio_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def evergreen_it_dev_folio_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def evergreen_it_dev_folio_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def evergreen_it_dev_folio_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def evergreen_it_dev_folio_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_evergreen_it_dev_folio_available",
    "evergreen_it_dev_folio_get_info",
    "evergreen_it_dev_folio_memory_add",
    "evergreen_it_dev_folio_memory_search",
    "evergreen_it_dev_folio_run",
]
