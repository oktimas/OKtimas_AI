"""rank_llm integration for OKTIMAS (565/550) — rag-graph.

Upstream : https://github.com/castorini/rank_llm
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: LLM-based reranking with listwise, pointwise and pairwise strategies.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 565, 'slug': 'castorini/rank_llm', 'name': 'rank_llm', 'license': 'Apache-2.0', 'domain': 'rag-graph', 'summary': 'LLM-based reranking with listwise, pointwise and pairwise strategies.', 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_castorini_rank_llm_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def castorini_rank_llm_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def castorini_rank_llm_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def castorini_rank_llm_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def castorini_rank_llm_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_castorini_rank_llm_available",
    "castorini_rank_llm_get_info",
    "castorini_rank_llm_memory_add",
    "castorini_rank_llm_memory_search",
    "castorini_rank_llm_run",
]
