"""pdfplumber integration for OKTIMAS (8355/550) — office-docs.

Upstream : https://github.com/jsvine/pdfplumber
License  : MIT
Tier     : native-offline
Ops      : demo | pdf_extract_plan | table_clean | pdf_probe | doc_plan | doc_structure_check | doc_export_budget | doc_field_matrix

What OKTIMAS does with it: pdfplumber (jsvine) — document plan, structure/reference check and export budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8355, 'slug': 'jsvine/pdfplumber', 'name': 'pdfplumber', 'license': 'MIT', 'domain': 'office-docs', 'summary': 'pdfplumber (jsvine) — document plan, structure/reference check and export budget.', 'extra_ops': ['pdf_extract_plan', 'table_clean', 'pdf_probe'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (GitHub API license.spdx_id, 2026-12-16)'}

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


def is_jsvine_pdfplumber_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jsvine_pdfplumber_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jsvine_pdfplumber_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jsvine_pdfplumber_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jsvine_pdfplumber_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jsvine_pdfplumber_available",
    "jsvine_pdfplumber_get_info",
    "jsvine_pdfplumber_memory_add",
    "jsvine_pdfplumber_memory_search",
    "jsvine_pdfplumber_run",
]
