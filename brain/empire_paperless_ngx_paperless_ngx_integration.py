"""paperless-ngx integration for OKTIMAS (7733/550) — document-ai.

Upstream : https://github.com/paperless-ngx/paperless-ngx
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | parse_plan | layout_plan | table_plan | ocr_budget | extract_plan

What OKTIMAS does with it: Paperless-ngx (paperless-ngx) — parse/layout/table plans, OCR budgets and field extraction plans.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7733, 'slug': 'paperless-ngx/paperless-ngx', 'name': 'paperless-ngx', 'license': 'GPL-3.0', 'domain': 'document-ai', 'summary': 'Paperless-ngx (paperless-ngx) — parse/layout/table plans, OCR budgets and field extraction plans.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (clone from LICENSE)'}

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


def is_paperless_ngx_paperless_ngx_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def paperless_ngx_paperless_ngx_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def paperless_ngx_paperless_ngx_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def paperless_ngx_paperless_ngx_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def paperless_ngx_paperless_ngx_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_paperless_ngx_paperless_ngx_available",
    "paperless_ngx_paperless_ngx_get_info",
    "paperless_ngx_paperless_ngx_memory_add",
    "paperless_ngx_paperless_ngx_memory_search",
    "paperless_ngx_paperless_ngx_run",
]
