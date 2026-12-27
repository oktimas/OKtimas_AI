"""OpenDocuments integration for OKTIMAS (4677/550) — rag-graph.

Upstream : https://github.com/joungminsung/OpenDocuments
License  : MIT
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: Self-hosted RAG platform for AI document search across GitHub, Notion, Google Drive, local files, and web sources with citations.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4677, 'slug': 'joungminsung/OpenDocuments', 'name': 'OpenDocuments', 'license': 'MIT', 'domain': 'rag-graph', 'summary': 'Self-hosted RAG platform for AI document search across GitHub, Notion, Google Drive, local files, and web sources with citations.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_joungminsung_opendocuments_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def joungminsung_opendocuments_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def joungminsung_opendocuments_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def joungminsung_opendocuments_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def joungminsung_opendocuments_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_joungminsung_opendocuments_available",
    "joungminsung_opendocuments_get_info",
    "joungminsung_opendocuments_memory_add",
    "joungminsung_opendocuments_memory_search",
    "joungminsung_opendocuments_run",
]
