"""reportlab-mirror integration for OKTIMAS (8383/550) — office-docs.

Upstream : https://github.com/MrBitBucket/reportlab-mirror
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | doc_plan | doc_structure_check | doc_export_budget | doc_field_matrix

What OKTIMAS does with it: reportlab-mirror (MrBitBucket) — document plan, structure/reference check and export budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8383, 'slug': 'MrBitBucket/reportlab-mirror', 'name': 'reportlab-mirror', 'license': 'BSD-3-Clause', 'domain': 'office-docs', 'summary': 'reportlab-mirror (MrBitBucket) — document plan, structure/reference check and export budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE)'}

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


def is_mrbitbucket_reportlab_mirror_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mrbitbucket_reportlab_mirror_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mrbitbucket_reportlab_mirror_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mrbitbucket_reportlab_mirror_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mrbitbucket_reportlab_mirror_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mrbitbucket_reportlab_mirror_available",
    "mrbitbucket_reportlab_mirror_get_info",
    "mrbitbucket_reportlab_mirror_memory_add",
    "mrbitbucket_reportlab_mirror_memory_search",
    "mrbitbucket_reportlab_mirror_run",
]
