"""MaskSearch integration for OKTIMAS (6957/550) — training-systems.

Upstream : https://github.com/Alibaba-NLP/MaskSearch
License  : unverified
Tier     : native-offline
Ops      : demo | config_review | train_plan | parallel_plan

What OKTIMAS does with it: Repo for "MaskSearch: A Universal Pre-Training Framework to Enhance Agentic Search Capability".

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6957, 'slug': 'Alibaba-NLP/MaskSearch', 'name': 'MaskSearch', 'license': 'unverified', 'domain': 'training-systems', 'summary': 'Repo for "MaskSearch: A Universal Pre-Training Framework to Enhance Agentic Search Capability".', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_alibaba_nlp_masksearch_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def alibaba_nlp_masksearch_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def alibaba_nlp_masksearch_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def alibaba_nlp_masksearch_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def alibaba_nlp_masksearch_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_alibaba_nlp_masksearch_available",
    "alibaba_nlp_masksearch_get_info",
    "alibaba_nlp_masksearch_memory_add",
    "alibaba_nlp_masksearch_memory_search",
    "alibaba_nlp_masksearch_run",
]
