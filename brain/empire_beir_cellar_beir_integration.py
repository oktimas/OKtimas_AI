"""BEIR integration for OKTIMAS (572/550) — rag-graph.

Upstream : https://github.com/beir-cellar/beir
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: Heterogeneous zero-shot IR benchmark across 18 datasets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 572, 'slug': 'beir-cellar/beir', 'name': 'BEIR', 'license': 'Apache-2.0', 'domain': 'rag-graph', 'summary': 'Heterogeneous zero-shot IR benchmark across 18 datasets.', 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_beir_cellar_beir_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def beir_cellar_beir_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def beir_cellar_beir_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def beir_cellar_beir_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def beir_cellar_beir_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_beir_cellar_beir_available",
    "beir_cellar_beir_get_info",
    "beir_cellar_beir_memory_add",
    "beir_cellar_beir_memory_search",
    "beir_cellar_beir_run",
]
