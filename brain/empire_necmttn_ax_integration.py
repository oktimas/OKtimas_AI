"""Ax integration for OKTIMAS (4842/550) — memory.

Upstream : https://github.com/Necmttn/ax
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: the agent experience layer · observability + memory for AI coding agents (Claude Code + Codex) · local-first, typed, yours.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4842, 'slug': 'Necmttn/ax', 'name': 'Ax', 'license': 'AGPL-3.0', 'domain': 'memory', 'summary': 'the agent experience layer · observability + memory for AI coding agents (Claude Code + Codex) · local-first, typed, yours.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_necmttn_ax_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def necmttn_ax_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def necmttn_ax_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def necmttn_ax_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def necmttn_ax_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_necmttn_ax_available",
    "necmttn_ax_get_info",
    "necmttn_ax_memory_add",
    "necmttn_ax_memory_search",
    "necmttn_ax_run",
]
