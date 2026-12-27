"""Scholar RAG Agent integration for OKTIMAS (6123/550) — rag-graph.

Upstream : https://github.com/Francis1998/scholar-rag-agent
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: Local-first RAG for systematic reviews. Compare BM25 and hybrid retrieval, screen papers independently, trace extractions to quotes, assess risk of bias and export PRISMA 2020 diagrams.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6123, 'slug': 'Francis1998/scholar-rag-agent', 'name': 'Scholar RAG Agent', 'license': 'NOASSERTION', 'domain': 'rag-graph', 'summary': 'Local-first RAG for systematic reviews. Compare BM25 and hybrid retrieval, screen papers independently, trace extractions to quotes, assess risk of bias and export PRISMA 2020 diagrams.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_francis1998_scholar_rag_agent_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def francis1998_scholar_rag_agent_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def francis1998_scholar_rag_agent_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def francis1998_scholar_rag_agent_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def francis1998_scholar_rag_agent_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_francis1998_scholar_rag_agent_available",
    "francis1998_scholar_rag_agent_get_info",
    "francis1998_scholar_rag_agent_memory_add",
    "francis1998_scholar_rag_agent_memory_search",
    "francis1998_scholar_rag_agent_run",
]
