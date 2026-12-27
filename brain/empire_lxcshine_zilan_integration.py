"""Zilan integration for OKTIMAS (6929/550) — rag-graph.

Upstream : https://github.com/lxcshine/zilan
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: 知澜 — 知识汇聚成澜：RAG、Agent 推理与自动Wiki一体化的智能知识中枢.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6929, 'slug': 'lxcshine/zilan', 'name': 'Zilan', 'license': 'NOASSERTION', 'domain': 'rag-graph', 'summary': '知澜 — 知识汇聚成澜：RAG、Agent 推理与自动Wiki一体化的智能知识中枢.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_lxcshine_zilan_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def lxcshine_zilan_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def lxcshine_zilan_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def lxcshine_zilan_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def lxcshine_zilan_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_lxcshine_zilan_available",
    "lxcshine_zilan_get_info",
    "lxcshine_zilan_memory_add",
    "lxcshine_zilan_memory_search",
    "lxcshine_zilan_run",
]
