"""PyMuPDF4LLM integration for OKTIMAS (1670/550) — document-ai.

Upstream : https://github.com/pymupdf/pymupdf4llm
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | parse_plan | table_plan | layout_plan | ocr_budget | extract_plan

What OKTIMAS does with it: Turns PDFs into LLM-ready Markdown with layout awareness.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1670, 'slug': 'pymupdf/pymupdf4llm', 'name': 'PyMuPDF4LLM', 'license': 'AGPL-3.0', 'domain': 'document-ai', 'summary': 'Turns PDFs into LLM-ready Markdown with layout awareness.', 'extra_ops': ['parse_plan', 'table_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE)'}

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


def is_pymupdf_pymupdf4llm_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pymupdf_pymupdf4llm_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pymupdf_pymupdf4llm_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pymupdf_pymupdf4llm_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pymupdf_pymupdf4llm_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_pymupdf_pymupdf4llm_available",
    "pymupdf_pymupdf4llm_get_info",
    "pymupdf_pymupdf4llm_memory_add",
    "pymupdf_pymupdf4llm_memory_search",
    "pymupdf_pymupdf4llm_run",
]
