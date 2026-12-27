"""Biaz integration for OKTIMAS (9643/550) — agent-architecture.

Upstream : https://github.com/Seren0721/Biaz
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Baiz（白泽）· Android 应用与后端 API 本地安全审查工作台.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9643, 'slug': 'Seren0721/Biaz', 'name': 'Biaz', 'license': 'AGPL-3.0', 'domain': 'agent-architecture', 'summary': 'Baiz（白泽）· Android 应用与后端 API 本地安全审查工作台.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_seren0721_biaz_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def seren0721_biaz_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def seren0721_biaz_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def seren0721_biaz_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def seren0721_biaz_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_seren0721_biaz_available",
    "seren0721_biaz_get_info",
    "seren0721_biaz_memory_add",
    "seren0721_biaz_memory_search",
    "seren0721_biaz_run",
]
