"""Evo 2 integration for OKTIMAS (1410/550) — protein-omics.

Upstream : https://github.com/ArcInstitute/evo2
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | sequence_model_plan | structure_plan | affinity_plan | design_plan

What OKTIMAS does with it: Long-context genomic foundation model covering all domains of life.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1410, 'slug': 'ArcInstitute/evo2', 'name': 'Evo 2', 'license': 'Apache-2.0', 'domain': 'protein-omics', 'summary': 'Long-context genomic foundation model covering all domains of life.', 'extra_ops': ['sequence_model_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_arcinstitute_evo2_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def arcinstitute_evo2_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def arcinstitute_evo2_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def arcinstitute_evo2_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def arcinstitute_evo2_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_arcinstitute_evo2_available",
    "arcinstitute_evo2_get_info",
    "arcinstitute_evo2_memory_add",
    "arcinstitute_evo2_memory_search",
    "arcinstitute_evo2_run",
]
