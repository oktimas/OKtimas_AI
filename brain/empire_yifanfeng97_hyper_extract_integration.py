"""Hyper-Extract integration for OKTIMAS (2847/550) — knowledge-ontology.

Upstream : https://github.com/yifanfeng97/Hyper-Extract
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | action_plan | ontology_check | concept_relate | schema_map

What OKTIMAS does with it: Turn unstructured text into structured knowledge with LLMs: graphs, hypergraphs and spatio-temporal extractions.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2847, 'slug': 'yifanfeng97/Hyper-Extract', 'name': 'Hyper-Extract', 'license': 'NOASSERTION', 'domain': 'knowledge-ontology', 'summary': 'Turn unstructured text into structured knowledge with LLMs: graphs, hypergraphs and spatio-temporal extractions.', 'extra_ops': ['action_plan'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_yifanfeng97_hyper_extract_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def yifanfeng97_hyper_extract_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def yifanfeng97_hyper_extract_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def yifanfeng97_hyper_extract_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def yifanfeng97_hyper_extract_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_yifanfeng97_hyper_extract_available",
    "yifanfeng97_hyper_extract_get_info",
    "yifanfeng97_hyper_extract_memory_add",
    "yifanfeng97_hyper_extract_memory_search",
    "yifanfeng97_hyper_extract_run",
]
