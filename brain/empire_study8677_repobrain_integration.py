"""Repobrain integration for OKTIMAS (3516/550) — rag-graph.

Upstream : https://github.com/study8677/repobrain
License  : MIT
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: Local code context for AI coding agents. Trace HTTP, gRPC and event dependencies across Git repos in one query. Works with Codex, Claude Code and MCP.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3516, 'slug': 'study8677/repobrain', 'name': 'Repobrain', 'license': 'MIT', 'domain': 'rag-graph', 'summary': 'Local code context for AI coding agents. Trace HTTP, gRPC and event dependencies across Git repos in one query. Works with Codex, Claude Code and MCP.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_study8677_repobrain_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def study8677_repobrain_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def study8677_repobrain_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def study8677_repobrain_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def study8677_repobrain_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_study8677_repobrain_available",
    "study8677_repobrain_get_info",
    "study8677_repobrain_memory_add",
    "study8677_repobrain_memory_search",
    "study8677_repobrain_run",
]
