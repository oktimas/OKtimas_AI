"""Stirling-PDF integration for OKTIMAS (7858/550) — pdf-tooling.

Upstream : https://github.com/Stirling-Tools/Stirling-PDF
License  : MIT
Tier     : native-offline
Ops      : demo | pdf_plan | pdf_structure_check | pdf_budget

What OKTIMAS does with it: Stirling-PDF (Stirling-Tools) — PDF plans, structure checks and PDF budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7858, 'slug': 'Stirling-Tools/Stirling-PDF', 'name': 'Stirling-PDF', 'license': 'MIT', 'domain': 'pdf-tooling', 'summary': 'Stirling-PDF (Stirling-Tools) — PDF plans, structure checks and PDF budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (clone from LICENSE)'}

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


def is_stirling_tools_stirling_pdf_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def stirling_tools_stirling_pdf_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def stirling_tools_stirling_pdf_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def stirling_tools_stirling_pdf_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def stirling_tools_stirling_pdf_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_stirling_tools_stirling_pdf_available",
    "stirling_tools_stirling_pdf_get_info",
    "stirling_tools_stirling_pdf_memory_add",
    "stirling_tools_stirling_pdf_memory_search",
    "stirling_tools_stirling_pdf_run",
]
