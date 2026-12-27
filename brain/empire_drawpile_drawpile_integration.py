"""Drawpile integration for OKTIMAS (4303/550) — notes.

Upstream : https://github.com/drawpile/Drawpile
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | notes_plan | md_check | notes_budget

What OKTIMAS does with it: Drawpile (drawpile) — note-graph plans, markdown checks and sync/storage budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4303, 'slug': 'drawpile/Drawpile', 'name': 'Drawpile', 'license': 'GPL-3.0', 'domain': 'notes', 'summary': 'Drawpile (drawpile) — note-graph plans, markdown checks and sync/storage budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE.txt)'}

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


def is_drawpile_drawpile_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def drawpile_drawpile_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def drawpile_drawpile_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def drawpile_drawpile_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def drawpile_drawpile_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_drawpile_drawpile_available",
    "drawpile_drawpile_get_info",
    "drawpile_drawpile_memory_add",
    "drawpile_drawpile_memory_search",
    "drawpile_drawpile_run",
]
