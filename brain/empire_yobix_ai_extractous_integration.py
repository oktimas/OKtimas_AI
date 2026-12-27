"""Extractous integration for OKTIMAS (1653/550) — document-ai.

Upstream : https://github.com/yobix-ai/extractous
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | extract_plan | parse_plan | layout_plan | table_plan | ocr_budget

What OKTIMAS does with it: Fast text and metadata extraction from many document formats.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1653, 'slug': 'yobix-ai/extractous', 'name': 'Extractous', 'license': 'Apache-2.0', 'domain': 'document-ai', 'summary': 'Fast text and metadata extraction from many document formats.', 'extra_ops': ['extract_plan', 'parse_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_yobix_ai_extractous_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def yobix_ai_extractous_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def yobix_ai_extractous_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def yobix_ai_extractous_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def yobix_ai_extractous_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_yobix_ai_extractous_available",
    "yobix_ai_extractous_get_info",
    "yobix_ai_extractous_memory_add",
    "yobix_ai_extractous_memory_search",
    "yobix_ai_extractous_run",
]
