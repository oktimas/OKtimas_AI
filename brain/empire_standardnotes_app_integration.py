"""app integration for OKTIMAS (4299/550) — notes.

Upstream : https://github.com/standardnotes/app
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | notes_plan | md_check | notes_budget

What OKTIMAS does with it: app (standardnotes) — note-graph plans, markdown checks and sync/storage budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4299, 'slug': 'standardnotes/app', 'name': 'app', 'license': 'AGPL-3.0', 'domain': 'notes', 'summary': 'app (standardnotes) — note-graph plans, markdown checks and sync/storage budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE)'}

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


def is_standardnotes_app_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def standardnotes_app_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def standardnotes_app_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def standardnotes_app_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def standardnotes_app_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_standardnotes_app_available",
    "standardnotes_app_get_info",
    "standardnotes_app_memory_add",
    "standardnotes_app_memory_search",
    "standardnotes_app_run",
]
