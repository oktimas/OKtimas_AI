"""Luckysheet integration for OKTIMAS (6256/550) — spreadsheet.

Upstream : https://github.com/dream-num/Luckysheet
License  : MIT
Tier     : native-offline
Ops      : demo | sheet_plan | formula_check | range_plan | pivot_plan

What OKTIMAS does with it: Luckysheet (dream-num) — sheet layout plan, formula dependency check and range/pivot planning.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6256, 'slug': 'dream-num/Luckysheet', 'name': 'Luckysheet', 'license': 'MIT', 'domain': 'spreadsheet', 'summary': 'Luckysheet (dream-num) — sheet layout plan, formula dependency check and range/pivot planning.', 'link_status': 'archived', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_dream_num_luckysheet_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def dream_num_luckysheet_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def dream_num_luckysheet_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def dream_num_luckysheet_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def dream_num_luckysheet_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_dream_num_luckysheet_available",
    "dream_num_luckysheet_get_info",
    "dream_num_luckysheet_memory_add",
    "dream_num_luckysheet_memory_search",
    "dream_num_luckysheet_run",
]
