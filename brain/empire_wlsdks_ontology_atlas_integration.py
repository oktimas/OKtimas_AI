"""Ontology Atlas integration for OKTIMAS (6032/550) — inference-serving.

Upstream : https://github.com/wlsdks/ontology-atlas
License  : MIT
Tier     : native-offline
Ops      : demo | capacity | quant_plan | config_review

What OKTIMAS does with it: A desktop app for work you hand to AI agents. You and your agent keep a Markdown map of your code or of a customer's organization, and every line says what it rests on. macOS, Linux and Windows (beta), with an MCP server for Claude Code…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6032, 'slug': 'wlsdks/ontology-atlas', 'name': 'Ontology Atlas', 'license': 'MIT', 'domain': 'inference-serving', 'summary': "A desktop app for work you hand to AI agents. You and your agent keep a Markdown map of your code or of a customer's organization, and every line says what it rests on. macOS, Linux and Windows (beta), with an MCP server for Claude Code…", 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_wlsdks_ontology_atlas_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def wlsdks_ontology_atlas_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def wlsdks_ontology_atlas_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def wlsdks_ontology_atlas_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def wlsdks_ontology_atlas_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_wlsdks_ontology_atlas_available",
    "wlsdks_ontology_atlas_get_info",
    "wlsdks_ontology_atlas_memory_add",
    "wlsdks_ontology_atlas_memory_search",
    "wlsdks_ontology_atlas_run",
]
