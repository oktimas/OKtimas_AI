"""VectorChord integration for OKTIMAS (1299/550) — vector-search.

Upstream : https://github.com/tensorchord/VectorChord
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | ann_config | vector_budget | index_plan | recall_estimate

What OKTIMAS does with it: Postgres extension for scalable vector search with IVF indexes.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1299, 'slug': 'tensorchord/VectorChord', 'name': 'VectorChord', 'license': 'AGPL-3.0', 'domain': 'vector-search', 'summary': 'Postgres extension for scalable vector search with IVF indexes.', 'extra_ops': ['ann_config', 'vector_budget'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE)'}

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


def is_tensorchord_vectorchord_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tensorchord_vectorchord_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tensorchord_vectorchord_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tensorchord_vectorchord_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tensorchord_vectorchord_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_tensorchord_vectorchord_available",
    "tensorchord_vectorchord_get_info",
    "tensorchord_vectorchord_memory_add",
    "tensorchord_vectorchord_memory_search",
    "tensorchord_vectorchord_run",
]
