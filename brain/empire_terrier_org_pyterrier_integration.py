"""PyTerrier integration for OKTIMAS (2188/550) — rag-graph.

Upstream : https://github.com/terrier-org/pyterrier
License  : MPL-2.0
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: Python API for reproducible IR experiments.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2188, 'slug': 'terrier-org/pyterrier', 'name': 'PyTerrier', 'license': 'MPL-2.0', 'domain': 'rag-graph', 'summary': 'Python API for reproducible IR experiments.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MPL-2.0 (read from LICENSE.txt)'}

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


def is_terrier_org_pyterrier_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def terrier_org_pyterrier_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def terrier_org_pyterrier_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def terrier_org_pyterrier_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def terrier_org_pyterrier_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_terrier_org_pyterrier_available",
    "terrier_org_pyterrier_get_info",
    "terrier_org_pyterrier_memory_add",
    "terrier_org_pyterrier_memory_search",
    "terrier_org_pyterrier_run",
]
