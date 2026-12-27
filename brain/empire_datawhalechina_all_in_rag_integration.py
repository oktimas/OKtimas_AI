"""all-in-rag integration for OKTIMAS (7706/550) — rag-graph.

Upstream : https://github.com/datawhalechina/all-in-rag
License  : unverified
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: All-in-rag (datawhalechina) — routing, ranking, chunking and graph extraction.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7706, 'slug': 'datawhalechina/all-in-rag', 'name': 'all-in-rag', 'license': 'unverified', 'domain': 'rag-graph', 'summary': 'All-in-rag (datawhalechina) — routing, ranking, chunking and graph extraction.', 'link_status': 'missing', 'license_verified': False, 'license_detail': 'unavailable: unreachable from clone, cards and raw.githubusercontent'}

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


def is_datawhalechina_all_in_rag_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def datawhalechina_all_in_rag_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def datawhalechina_all_in_rag_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def datawhalechina_all_in_rag_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def datawhalechina_all_in_rag_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_datawhalechina_all_in_rag_available",
    "datawhalechina_all_in_rag_get_info",
    "datawhalechina_all_in_rag_memory_add",
    "datawhalechina_all_in_rag_memory_search",
    "datawhalechina_all_in_rag_run",
]
