"""img2table integration for OKTIMAS (1667/550) — document-ai.

Upstream : https://github.com/xavctn/img2table
License  : MIT
Tier     : native-offline
Ops      : demo | table_plan | layout_plan | parse_plan | ocr_budget | extract_plan

What OKTIMAS does with it: Extracts tables from images and PDFs into dataframes.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1667, 'slug': 'xavctn/img2table', 'name': 'img2table', 'license': 'MIT', 'domain': 'document-ai', 'summary': 'Extracts tables from images and PDFs into dataframes.', 'extra_ops': ['table_plan', 'layout_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE.txt)'}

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


def is_xavctn_img2table_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def xavctn_img2table_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def xavctn_img2table_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def xavctn_img2table_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def xavctn_img2table_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_xavctn_img2table_available",
    "xavctn_img2table_get_info",
    "xavctn_img2table_memory_add",
    "xavctn_img2table_memory_search",
    "xavctn_img2table_run",
]
