"""memos integration for OKTIMAS (7895/550) — notes.

Upstream : https://github.com/usememos/memos
License  : MIT
Tier     : native-offline
Ops      : demo | notes_plan | md_check | notes_budget

What OKTIMAS does with it: Memos (usememos) — notes plans, markdown checks and notes budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7895, 'slug': 'usememos/memos', 'name': 'memos', 'license': 'MIT', 'domain': 'notes', 'summary': 'Memos (usememos) — notes plans, markdown checks and notes budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (clone from LICENSE)'}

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


def is_usememos_memos_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def usememos_memos_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def usememos_memos_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def usememos_memos_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def usememos_memos_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_usememos_memos_available",
    "usememos_memos_get_info",
    "usememos_memos_memory_add",
    "usememos_memos_memory_search",
    "usememos_memos_run",
]
