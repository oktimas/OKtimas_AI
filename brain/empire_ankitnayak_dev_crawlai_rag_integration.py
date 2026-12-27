"""CrawlAI RAG integration for OKTIMAS (6773/550) — rag-graph.

Upstream : https://github.com/AnkitNayak-dev/CrawlAI-RAG
License  : MIT
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: CrawlAI RAG is an AI-powered website intelligence platform that allows users to crawl entire websites, index their content, and ask natural-language questions using Retrieval-Augmented Generation (RAG). It transforms static websites into…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6773, 'slug': 'AnkitNayak-dev/CrawlAI-RAG', 'name': 'CrawlAI RAG', 'license': 'MIT', 'domain': 'rag-graph', 'summary': 'CrawlAI RAG is an AI-powered website intelligence platform that allows users to crawl entire websites, index their content, and ask natural-language questions using Retrieval-Augmented Generation (RAG). It transforms static websites into…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_ankitnayak_dev_crawlai_rag_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ankitnayak_dev_crawlai_rag_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ankitnayak_dev_crawlai_rag_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ankitnayak_dev_crawlai_rag_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ankitnayak_dev_crawlai_rag_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ankitnayak_dev_crawlai_rag_available",
    "ankitnayak_dev_crawlai_rag_get_info",
    "ankitnayak_dev_crawlai_rag_memory_add",
    "ankitnayak_dev_crawlai_rag_memory_search",
    "ankitnayak_dev_crawlai_rag_run",
]
