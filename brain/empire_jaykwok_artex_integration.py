"""ARTEX integration for OKTIMAS (4842/550) — benchmark.

Upstream : https://github.com/jaykwok/ARTEX
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | grade | report | needle | normalize

What OKTIMAS does with it: ARTEX：AI 自主渗透测试系统（Go / Eino ADK + React / Vite，内嵌 SQLite），基于 Autumn-27/ARTEX v0.3.15（e6ec569，AGPL-3.0）。原版 v0.3.15 下载说明与恢复指引见 README。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4842, 'slug': 'jaykwok/ARTEX', 'name': 'ARTEX', 'license': 'AGPL-3.0', 'domain': 'benchmark', 'summary': 'ARTEX：AI 自主渗透测试系统（Go / Eino ADK + React / Vite，内嵌 SQLite），基于 Autumn-27/ARTEX v0.3.15（e6ec569，AGPL-3.0）。原版 v0.3.15 下载说明与恢复指引见 README。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_jaykwok_artex_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jaykwok_artex_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jaykwok_artex_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jaykwok_artex_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jaykwok_artex_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jaykwok_artex_available",
    "jaykwok_artex_get_info",
    "jaykwok_artex_memory_add",
    "jaykwok_artex_memory_search",
    "jaykwok_artex_run",
]
