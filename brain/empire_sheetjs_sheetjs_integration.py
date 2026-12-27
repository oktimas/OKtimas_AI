"""sheetjs integration for OKTIMAS (6254/550) — spreadsheet.

Upstream : https://github.com/SheetJS/sheetjs
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | sheet_plan | formula_check | range_plan | pivot_plan

What OKTIMAS does with it: sheetjs (SheetJS) — sheet layout plan, formula dependency check and range/pivot planning.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6254, 'slug': 'SheetJS/sheetjs', 'name': 'sheetjs', 'license': 'Apache-2.0', 'domain': 'spreadsheet', 'summary': 'sheetjs (SheetJS) — sheet layout plan, formula dependency check and range/pivot planning.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_sheetjs_sheetjs_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def sheetjs_sheetjs_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def sheetjs_sheetjs_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def sheetjs_sheetjs_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def sheetjs_sheetjs_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_sheetjs_sheetjs_available",
    "sheetjs_sheetjs_get_info",
    "sheetjs_sheetjs_memory_add",
    "sheetjs_sheetjs_memory_search",
    "sheetjs_sheetjs_run",
]
